import os
import re
import shutil
import smtplib
import sys
import threading
import time
from email.message import EmailMessage

# ───────────────────────── KONFIGURASI ─────────────────────────
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_FROM = "rumahotpxcode@gmail.com"
SMTP_USER = SMTP_FROM
SMTP_PASS = "jofg rfth qgdu hnga".replace(" ", "")
EMAIL_TO = "abuse@telegram.org"
# ───────────────────────────────────────────────────────────────

os.system("")  # aktifkan ANSI di Windows terminal


def rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"


RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"

C_PURPLE = rgb(167, 139, 250)
C_BLUE = rgb(96, 165, 250)
C_CYAN = rgb(34, 211, 238)
C_GREEN = rgb(74, 222, 128)
C_YELLOW = rgb(250, 204, 21)
C_ORANGE = rgb(251, 146, 60)
C_RED = rgb(248, 113, 113)
C_PINK = rgb(244, 114, 182)
C_GRAY = rgb(148, 163, 184)
C_WHITE = rgb(241, 245, 249)

ANSI_RE = re.compile(r"\033\[[0-9;]*m")


def visible_len(text):
    return len(ANSI_RE.sub("", text))


def width():
    return max(56, min(shutil.get_terminal_size((72, 20)).columns - 2, 78))


def gradient(text, start, end):
    out = []
    n = max(len(text) - 1, 1)
    for i, ch in enumerate(text):
        r = int(start[0] + (end[0] - start[0]) * i / n)
        g = int(start[1] + (end[1] - start[1]) * i / n)
        b = int(start[2] + (end[2] - start[2]) * i / n)
        out.append(f"{rgb(r, g, b)}{ch}")
    return "".join(out) + RESET


def line_gradient(w):
    return gradient("━" * w, (167, 139, 250), (34, 211, 238))


def box(title, rows, color=C_PURPLE):
    w = width()
    inner = w - 2
    top_title = f" {title} "
    fill = inner - len(top_title) - 1
    print(f"{color}╭─{BOLD}{top_title}{RESET}{color}{'─' * fill}╮{RESET}")
    for row in rows:
        pad = inner - visible_len(row) - 2
        print(f"{color}│{RESET} {row}{' ' * max(pad, 0)} {color}│{RESET}")
    print(f"{color}╰{'─' * inner}╯{RESET}")


def badge(text, color):
    return f"{color}{BOLD}[ {text} ]{RESET}"


def step(num, total, label):
    print(f"\n{C_PURPLE}{BOLD}◆ LANGKAH {num}/{total}{RESET} {C_GRAY}│{RESET} {C_WHITE}{BOLD}{label}{RESET}")


def ask(label, optional=False):
    tag = f" {DIM}{C_GRAY}(opsional){RESET}" if optional else ""
    return input(f"  {C_CYAN}❯{RESET} {C_WHITE}{label}{RESET}{tag}{C_CYAN}: {RESET}").strip()


def ok(msg):
    print(f"  {C_GREEN}✔{RESET} {msg}")


def warn(msg):
    print(f"  {C_YELLOW}⚠{RESET} {C_YELLOW}{msg}{RESET}")


def err(msg):
    print(f"  {C_RED}✖ {msg}{RESET}")


def banner():
    os.system("cls" if os.name == "nt" else "clear")
    w = width()
    art = [
        "████████╗ ██████╗     ██████╗ ███████╗██████╗  ██████╗ ██████╗ ████████╗",
        "╚══██╔══╝██╔════╝     ██╔══██╗██╔════╝██╔══██╗██╔═══██╗██╔══██╗╚══██╔══╝",
        "   ██║   ██║  ███╗    ██████╔╝█████╗  ██████╔╝██║   ██║██████╔╝   ██║   ",
        "   ██║   ██║   ██║    ██╔══██╗██╔══╝  ██╔═══╝ ██║   ██║██╔══██╗   ██║   ",
        "   ██║   ╚██████╔╝    ██║  ██║███████╗██║     ╚██████╔╝██║  ██║   ██║   ",
        "   ╚═╝    ╚═════╝     ╚═╝  ╚═╝╚══════╝╚═╝      ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ",
    ]
    print()
    if w >= 76:
        palette = [
            ((167, 139, 250), (96, 165, 250)),
            ((150, 150, 250), (80, 180, 250)),
            ((130, 160, 250), (60, 195, 245)),
            ((110, 175, 250), (45, 205, 240)),
            ((90, 185, 248), (34, 211, 238)),
            ((70, 200, 245), (34, 225, 230)),
        ]
        for text, (a, b) in zip(art, palette):
            print("  " + gradient(text, a, b))
    else:
        print("  " + gradient("TELEGRAM REPORT ASSISTANT", (167, 139, 250), (34, 211, 238)))
    print()
    print("  " + line_gradient(w - 2))
    sub = "TELEGRAM REPORT ASSISTANT  •  PREMIUM EDITION"
    print(f"  {C_GRAY}{sub.center(w - 2)}{RESET}")
    print("  " + line_gradient(w - 2))
    print()


def multiline_input(prompt):
    print(f"  {C_CYAN}❯{RESET} {C_WHITE}{prompt}{RESET}")
    print(f"    {DIM}{C_GRAY}Ketik {C_YELLOW}END{C_GRAY} pada baris baru jika sudah selesai.{RESET}")
    lines = []
    while True:
        try:
            line = input(f"    {C_PURPLE}┃{RESET} ")
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines).strip()


class Spinner:
    frames = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self, text):
        self.text = text
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        i = 0
        while not self._stop.is_set():
            frame = self.frames[i % len(self.frames)]
            sys.stdout.write(f"\r  {C_CYAN}{frame}{RESET} {C_WHITE}{self.text}{RESET}   ")
            sys.stdout.flush()
            i += 1
            time.sleep(0.08)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join()
        sys.stdout.write("\r" + " " * (visible_len(self.text) + 12) + "\r")
        sys.stdout.flush()

    def update(self, text):
        self.text = text


def progress(label, seconds=0.9):
    w = 28
    for i in range(w + 1):
        pct = int(i / w * 100)
        bar = f"{C_PURPLE}{'█' * i}{C_GRAY}{'░' * (w - i)}{RESET}"
        sys.stdout.write(f"\r  {C_WHITE}{label}{RESET} {bar} {C_CYAN}{pct:>3}%{RESET}")
        sys.stdout.flush()
        time.sleep(seconds / w)
    print()


def main():
    banner()

    box(
        "INFO KONEKSI",
        [
            f"{C_GRAY}Pengirim {RESET}{C_WHITE}: {C_GREEN}{SMTP_FROM}{RESET}",
            f"{C_GRAY}Penerima {RESET}{C_WHITE}: {C_ORANGE}{EMAIL_TO}{RESET}",
            f"{C_GRAY}Server   {RESET}{C_WHITE}: {C_BLUE}{SMTP_SERVER}:{SMTP_PORT}{RESET} {badge('TLS', C_GREEN)}",
        ],
        C_BLUE,
    )
    print()
    box(
        "PERHATIAN",
        [
            f"{C_YELLOW}Gunakan hanya untuk laporan yang jujur dan berdasarkan{RESET}",
            f"{C_YELLOW}pengalaman/bukti yang benar-benar kamu miliki.{RESET}",
        ],
        C_YELLOW,
    )

    # ── Langkah 1
    step(1, 3, "Target Akun")
    username = ask("Username Telegram (@username)")
    if username and not username.startswith("@"):
        username = "@" + username
    if not username or any(ch.isspace() for ch in username) or len(username) < 2:
        err("Masukkan username Telegram yang valid.")
        return
    ok(f"Target: {C_PINK}{BOLD}{username}{RESET}")

    # ── Langkah 2
    step(2, 3, "Alasan Laporan")
    reason = multiline_input("Jelaskan alasan laporan:")
    if not reason:
        err("Alasan laporan wajib diisi.")
        return
    ok(f"Alasan tersimpan {C_GRAY}({len(reason)} karakter){RESET}")

    # ── Langkah 3
    step(3, 3, "Detail Pembayaran")
    amount = ask("Nominal pembayaran", True) or "Tidak disebutkan"
    date = ask("Tanggal transaksi", True) or "Tidak disebutkan"
    method = ask("Metode pembayaran", True) or "Tidak disebutkan"
    reference = ask("ID/referensi transaksi", True) or "Tidak tersedia"

    body = f"""Hello Telegram Support Team,

I would like to submit a report about the following Telegram account.
Please review the information and determine whether it violates Telegram's rules.

Reported username: {username}

Description of the incident:
{reason}

Payment details (if applicable):
Amount: {amount}
Date: {date}
Payment method: {method}
Transaction reference: {reference}

I understand that this report will be reviewed by your moderation team.
I can provide genuine supporting evidence, such as a payment receipt,
if requested. I am reporting this in good faith and ask that you
investigate the matter.

Thank you.
"""

    message = EmailMessage()
    message["From"] = SMTP_FROM
    message["To"] = EMAIL_TO
    message["Subject"] = f"Account report: {username}"
    message.set_content(body)

    # ── Ringkasan
    print()
    short = reason.replace("\n", " ")
    short = short[:120] + ("…" if len(short) > 120 else "")
    box(
        "RINGKASAN LAPORAN",
        [
            f"{C_GRAY}Username  {RESET}{C_WHITE}: {C_PINK}{BOLD}{username}{RESET}",
            f"{C_GRAY}Tujuan    {RESET}{C_WHITE}: {C_ORANGE}{EMAIL_TO}{RESET}",
            f"{C_GRAY}Alasan    {RESET}{C_WHITE}: {short}{RESET}",
            f"{C_GRAY}Nominal   {RESET}{C_WHITE}: {amount}{RESET}",
            f"{C_GRAY}Tanggal   {RESET}{C_WHITE}: {date}{RESET}",
            f"{C_GRAY}Metode    {RESET}{C_WHITE}: {method}{RESET}",
            f"{C_GRAY}Referensi {RESET}{C_WHITE}: {reference}{RESET}",
        ],
        C_PURPLE,
    )

    print()
    confirm = input(
        f"  {C_YELLOW}{BOLD}?{RESET} Kirim satu email laporan ini? "
        f"Ketik {C_GREEN}{BOLD}SEND{RESET} untuk konfirmasi: "
    ).strip()
    if confirm != "SEND":
        print()
        print(f"  {badge('DIBATALKAN', C_YELLOW)} {C_GRAY}Email tidak dikirim.{RESET}\n")
        return

    # ── Kirim
    print()
    try:
        progress("Menyiapkan laporan  ")
        with Spinner("Menghubungkan ke Gmail...") as sp:
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30)
            server.ehlo()
            sp.update("Mengamankan koneksi (TLS)...")
            server.starttls()
            server.ehlo()
            sp.update("Login ke akun pengirim...")
            server.login(SMTP_USER, SMTP_PASS)
            sp.update("Mengirim email laporan...")
            server.send_message(message)
            server.quit()

        print()
        box(
            "BERHASIL",
            [
                f"{badge('SENT', C_GREEN)} {C_WHITE}Email laporan telah dikirim.{RESET}",
                f"{C_GRAY}Dari  : {C_WHITE}{SMTP_FROM}{RESET}",
                f"{C_GRAY}Ke    : {C_WHITE}{EMAIL_TO}{RESET}",
                f"{DIM}{C_GRAY}Catatan: pengiriman email bukan jaminan akun akan dikenai sanksi.{RESET}",
            ],
            C_GREEN,
        )
    except smtplib.SMTPAuthenticationError:
        print()
        box(
            "GAGAL LOGIN",
            [
                f"{badge('AUTH', C_RED)} {C_WHITE}Login Gmail gagal.{RESET}",
                f"{C_GRAY}Periksa SMTP_PASS (App Password Gmail) di report.py.{RESET}",
            ],
            C_RED,
        )
    except (smtplib.SMTPException, OSError) as error:
        print()
        box(
            "GAGAL MENGIRIM",
            [
                f"{badge('ERROR', C_RED)} {C_WHITE}{str(error)[:60]}{RESET}",
                f"{C_GRAY}Cek koneksi internet lalu coba lagi.{RESET}",
            ],
            C_RED,
        )
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n  {badge('STOP', C_YELLOW)} {C_GRAY}Program dihentikan.{RESET}\n")
        sys.exit(0)
