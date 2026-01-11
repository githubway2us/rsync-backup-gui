import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import re

class RsyncBackupApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Backup ด้วย rsync")
        self.root.geometry("900x550")

        title = tk.Label(
            root,
            text="สำรองข้อมูล Rsync",
            font=("TH Sarabun New", 22, "bold")
        )
        title.pack(pady=10)

        frame = ttk.Frame(root)
        frame.pack(fill="x", padx=20)

        ttk.Label(frame, text="Source (ต้นทาง):").grid(row=0, column=0, sticky="w")
        self.src_entry = ttk.Entry(frame)
        self.src_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        ttk.Label(frame, text="Destination (ปลายทาง):").grid(row=1, column=0, sticky="w")
        self.dst_entry = ttk.Entry(frame)
        self.dst_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        frame.columnconfigure(1, weight=1)

        self.src_entry.insert(
            0, "/home/geomanss/Documents/Production/transport-flask"
        )
        self.dst_entry.insert(
            0, "/mnt/hdd/backup-Production/transport/transport_flask"
        )

        self.backup_btn = ttk.Button(
            root,
            text="เริ่มสำรองข้อมูล (rsync)",
            command=self.start_backup
        )
        self.backup_btn.pack(pady=10)

        self.log = tk.Text(root, height=20)
        self.log.pack(fill="both", expand=True, padx=20, pady=10)

    def start_backup(self):
        src = self.src_entry.get().strip()
        dst = self.dst_entry.get().strip()

        if not src or not dst:
            messagebox.showerror("Error", "กรุณาระบุ Source และ Destination")
            return

        self.log.delete("1.0", tk.END)
        self.backup_btn.config(state="disabled")

        threading.Thread(
            target=self.run_rsync,
            args=(src, dst),
            daemon=True
        ).start()

    def run_rsync(self, src, dst):
        cmd = [
            "rsync",
            "-avh",
            "--progress",
            "--stats",
            src,
            dst
        ]

        self.log.insert(tk.END, f"Running command:\n{' '.join(cmd)}\n\n")

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        output_lines = []

        for line in process.stdout:
            output_lines.append(line)
            self.log.insert(tk.END, line)
            self.log.see(tk.END)

        process.wait()
        self.backup_btn.config(state="normal")

        if process.returncode == 0:
            files, size = self.parse_stats(output_lines)
            messagebox.showinfo(
                "สำรองข้อมูลสำเร็จ",
                f"✅ สำรองข้อมูลเรียบร้อย\n\n"
                f"📄 จำนวนไฟล์: {files} ไฟล์\n"
                f"💾 ขนาดข้อมูล: {size}"
            )
        else:
            messagebox.showerror(
                "ผิดพลาด",
                "เกิดข้อผิดพลาดระหว่างการสำรองข้อมูล"
            )

    def parse_stats(self, lines):
        files = "ไม่ทราบ"
        size = "ไม่ทราบ"

        for line in lines:
            if "Number of regular files transferred" in line:
                files = re.findall(r"\d+", line)[0]
            elif "Total transferred file size" in line:
                size = line.split(":")[1].strip()

        return files, size


if __name__ == "__main__":
    root = tk.Tk()
    app = RsyncBackupApp(root)
    root.mainloop()
