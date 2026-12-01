"""Extract text from the user's tax documents so Claude can read them.

Usage:
  python extract_docs.py <documents folder>                  # Claude runs this
  python extract_docs.py <documents folder> --ask-passwords  # the USER runs this (with the ! prefix)

Writes <folder>/itr-work/extracted/<name>.txt for each PDF, JSON, CSV, TXT, XLSX file.
Password-protected PDFs (AIS/TIS/26AS use PAN + date of birth) are listed as ENCRYPTED and
skipped, unless --ask-passwords is given. Then the password is read with getpass, so it never
appears in the conversation, the command line, or any file. Decrypted PDFs are not saved;
only the text is.
"""
import argparse
import csv
import getpass
import json
import sys
from pathlib import Path


def pdf_text(path, password=None):
    try:
        import pdfplumber  # better tables
        with pdfplumber.open(str(path), password=password or "") as pdf:
            out = []
            for i, page in enumerate(pdf.pages, 1):
                out.append(f"\n===== page {i} =====\n")
                out.append(page.extract_text() or "")
                for t in page.extract_tables() or []:
                    out.append("\n[table]\n" + "\n".join(" | ".join(c or "" for c in row) for row in t))
            return "".join(out)
    except ImportError:
        pass
    from pypdf import PdfReader
    r = PdfReader(str(path))
    if r.is_encrypted:
        if not password or not r.decrypt(password):
            raise PermissionError("encrypted")
    return "".join(f"\n===== page {i} =====\n{p.extract_text() or ''}" for i, p in enumerate(r.pages, 1))


def is_encrypted(path):
    try:
        from pypdf import PdfReader
        r = PdfReader(str(path))
        if not r.is_encrypted:
            return False
        try:
            return not r.decrypt("")  # some PDFs have an empty user password
        except Exception:
            return True
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--ask-passwords", action="store_true")
    a = ap.parse_args()
    root = Path(a.folder)
    out = root / "itr-work" / "extracted"
    out.mkdir(parents=True, exist_ok=True)
    done, encrypted, failed = [], [], []
    for f in sorted(root.iterdir()):
        if not f.is_file():
            continue
        ext = f.suffix.lower()
        try:
            if ext == ".pdf":
                if is_encrypted(f):
                    if not a.ask_passwords:
                        encrypted.append(f.name)
                        continue
                    pw = getpass.getpass(f"Password for {f.name} (not shown): ")
                    text = pdf_text(f, pw)
                else:
                    text = pdf_text(f)
            elif ext == ".json":
                text = json.dumps(json.loads(f.read_text(encoding="utf-8-sig")), indent=1, ensure_ascii=False)
            elif ext in (".csv", ".txt"):
                text = f.read_text(encoding="utf-8-sig", errors="replace")
            elif ext in (".xlsx", ".xls"):
                import openpyxl
                wb = openpyxl.load_workbook(f, data_only=True, read_only=True)
                text = "\n".join(f"\n===== sheet {ws.title} =====\n" + "\n".join(
                    " | ".join("" if c is None else str(c) for c in row) for row in ws.iter_rows(values_only=True))
                    for ws in wb.worksheets)
            else:
                continue
            (out / (f.stem + ".txt")).write_text(text, encoding="utf-8")
            done.append(f.name)
        except PermissionError:
            failed.append(f"{f.name} (wrong password)")
        except Exception as e:  # keep going; report at the end
            failed.append(f"{f.name} ({type(e).__name__}: {e})")
    for n in done:
        print(f"OK: {n}")
    for n in encrypted:
        print(f"ENCRYPTED: {n}")
    for n in failed:
        print(f"FAILED: {n}")
    if encrypted:
        print("\nSome PDFs are password-protected (AIS/TIS/26AS use PAN + DOB). Ask the user to run:\n"
              f'  ! python "{Path(__file__).resolve()}" "{root.resolve()}" --ask-passwords\n'
              "or to download the AIS JSON instead.")
    print(f"\nText written to {out}")


if __name__ == "__main__":
    sys.exit(main())
