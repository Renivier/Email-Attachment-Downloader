import imaplib
from imaplib import IMAP4_SSL
import time
import email
from email.message import Message
from email.header import decode_header
from pathlib import Path
import json
from dotenv import load_dotenv
import os
from typing import List, Tuple, Optional, Union, Any

load_dotenv()

CHECKPOINT_FILE: Path = Path("checkpoint.json")
EMAIL_ADDRESS: Optional[str] = os.getenv("EMAIL_ADDRESS")
EMAIL_APP_PASSWORD: Optional[str] = os.getenv("EMAIL_APP_PASSWORD")

ATTACHMENTS_DIR: Path = Path("Mail_Attachments")
SAFE_DIR: Path = ATTACHMENTS_DIR / "Safe_Files"
DANGER_DIR: Path = ATTACHMENTS_DIR / "Dangerous_Files"

ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
SAFE_DIR.mkdir(parents=True, exist_ok=True)
DANGER_DIR.mkdir(parents=True, exist_ok=True)

DANGEROUS_EXTENSIONS: set[str] = {
    '.exe', '.msi', '.bat', '.sh', '.cmd', '.vbs', '.ps1',
    '.scr', '.jar', '.js', '.vbe', '.jse', '.wsf', '.wsh'
}
def sender_filter() -> str:
    sender_address: str = input("Enter sender email to filter (press Enter for no filter): ")
    return sender_address


def load_checkpoint() -> int:
    checkpoint_data: dict[str, Any]
    checkpoint_value: int
    if not CHECKPOINT_FILE.exists():
        return 0
    with CHECKPOINT_FILE.open("r", encoding="utf-8") as f:
        checkpoint_data = json.load(f)
        checkpoint_value = checkpoint_data.get("checkpoint", 0)
        return checkpoint_value

def save_checkpoint(checkpoint: int) -> None:
    tmp_file: Path = CHECKPOINT_FILE.with_suffix(".tmp")
    with tmp_file.open("w", encoding="utf-8") as f:
        json.dump({"checkpoint": checkpoint}, f)
    tmp_file.replace(CHECKPOINT_FILE)

def sanitizer(name: str) -> str:
    forbidden_chars: List[str] = ['\\', '/', ':', '*', '?', '"', '<', '>', '|']
    sanitized_name: str = name
    for char in forbidden_chars:
        sanitized_name = sanitized_name.replace(char, '_')
    final_name: str = sanitized_name.strip(' .')[:150]
    return final_name

def decode_bytes(raw_var: Union[str, bytes]) -> str:
    decoded_value: str
    if isinstance(raw_var, str):
        decoded_value = raw_var
    else:
        decoded_tuple: Tuple[bytes, Optional[str]] = decode_header(raw_var)[0]
        decoded_bytes, encoding = decoded_tuple
        if isinstance(decoded_bytes, bytes):
            decoded_value = decoded_bytes.decode(encoding or "utf-8", errors="ignore")
        else:
            decoded_value = str(decoded_bytes)
    return decoded_value

def connect_to_mailbox() -> IMAP4_SSL:
    mailbox: IMAP4_SSL
    if not EMAIL_ADDRESS or not EMAIL_APP_PASSWORD:
        raise ValueError("EMAIL_ADDRESS or EMAIL_APP_PASSWORD not set in environment.")
    mailbox = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    mailbox.login(EMAIL_ADDRESS, EMAIL_APP_PASSWORD)
    mailbox.select("INBOX")
    return mailbox

mail: IMAP4_SSL = connect_to_mailbox()

def get_new_uids_since(checkpoint: int, filtered_adr: str) -> Tuple[List[int], int]:
    if filtered_adr:
        search_criteria = f'(UID {checkpoint+1}:* FROM "{filtered_adr}")'
    else:
        search_criteria = f'(UID {checkpoint+1}:*)'
    result: str
    data: List[Union[Tuple[bytes, bytes], bytes]]
    result, data = mail.uid('search', None, search_criteria)
    new_uids: List[int] = []
    new_checkpoint: int = checkpoint

    if result == 'OK' and data and data[0]:
        all_uids: List[int] = [int(uid.decode()) for uid in data[0].split()]
        new_uids = [uid for uid in all_uids if uid > checkpoint]
        new_checkpoint = max(new_uids) if new_uids else checkpoint

    return new_uids, new_checkpoint

def get_mail(new_uids: List[int]) -> None:
    for uid in new_uids:
        result: str
        data: List[bytes]
        result, data = mail.uid('fetch', str(uid), '(RFC822)')
        if result != 'OK' or not data or not data[0]:
            continue

        msg: Message = email.message_from_bytes(data[0][1])
        sender_raw: str = msg.get("From", "unknown")
        subject_raw: str = msg.get("Subject", "no_subject")
        sender: str = sanitizer(decode_bytes(sender_raw).split('@')[0])
        subject: str = sanitizer(decode_bytes(subject_raw))

        for part in msg.walk():
            filename_raw: Optional[str] = part.get_filename()
            if filename_raw:
                filename_safe: str = sanitizer(decode_bytes(filename_raw))
                decoded_filename: Path = Path(filename_safe)
                clean_name: str = decoded_filename.stem
                extension: str = decoded_filename.suffix.lower()
                file_is_safe: bool = extension not in DANGEROUS_EXTENSIONS
                full_filename: str = f"{sender}_{subject}_{clean_name}_{uid}{extension}"
                filepath: Path = SAFE_DIR / full_filename if file_is_safe else DANGER_DIR / full_filename
                payload: Optional[bytes] = part.get_payload(decode=True)
                if payload:
                    with filepath.open('wb') as f:
                        f.write(payload)
        mail.uid('store', str(uid), '+FLAGS', '\\Seen')

def check_for_new_mails(filtered_adr: str) -> None:
    global mail
    checkpoint: int = load_checkpoint()
    while True:
        try:
            mail.select("INBOX")
            new_uids: List[int]
            new_uids, checkpoint = get_new_uids_since(checkpoint, filtered_adr)
            if new_uids:
                get_mail(new_uids)

            save_checkpoint(checkpoint)
            time.sleep(30)
        except Exception as e:
            print(f"[Error] {e}, reconnecting in 10 seconds...")
            time.sleep(10)
            try:
                mail = connect_to_mailbox()
            except Exception as reconnect_error:
                print(f"[Reconnect failed] {reconnect_error}, will retry...")
                continue




if __name__ == "__main__":
    filtered_adr = sender_filter()
    check_for_new_mails(filtered_adr)
