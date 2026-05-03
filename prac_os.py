import tkinter as tk
from tkinter import ttk, messagebox

class SchedulerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CPU Scheduler Pro - Slim")
        self.root.geometry("850x820")
        self.root.configure(bg="#1a1a2e")
        self.procs, self.counter = [], 1
        
        # UI Inputs (Burst first, then Arrival)
        f = tk.Frame(root, bg="#1a1a2e", pady=20); f.pack(fill="x", padx=20)
        st = {"fg": "white", "bg": "#1a1a2e", "font": ("Arial", 10, "bold")}
        self.burst, self.arr = tk.Entry(f, width=10), tk.Entry(f, width=10)
        
        for i, (txt, ent) in enumerate([("Burst:", self.burst), ("Arrival:", self.arr)]):
            tk.Label(f, text=txt, **st).grid(row=0, column=i*2)
            ent.grid(row=0, column=i*2+1, padx=5)
        
        tk.Button(f, text="Add +", command=self.add, bg="#16213e", fg="cyan", width=8).grid(row=0, column=4)
        tk.Button(f, text="Reset", command=self.reset, bg="#4e4e4e", fg="white").grid(row=0, column=5, padx=5)

        af = tk.Frame(root, bg="#1a1a2e"); af.pack(pady=5)
        self.algo = ttk.Combobox(af, values=["FCFS", "Round Robin"], state="readonly")
        self.algo.set("FCFS"); self.algo.pack(side="left")
        self.q_l, self.q_e = tk.Label(af, text=" Quantum:", **st), tk.Entry(af, width=8)
        self.algo.bind("<<ComboboxSelected>>", lambda e: [self.q_l.pack(side="left"), self.q_e.pack(side="left")] if self.algo.get()=="Round Robin" else [self.q_l.pack_forget(), self.q_e.pack_forget()])

        tk.Button(root, text="RUN ALGORITHM", command=self.run, bg="#e94560", fg="white", font=("Arial", 12, "bold"), width=20).pack(pady=10)
        self.tree = ttk.Treeview(root, columns=(1,2,3), show='headings', height=6)
        for i, h in enumerate(["ID", "Burst", "Arrival"], 1): self.tree.heading(i, text=h)
        self.tree.pack(pady=10, fill="x", padx=20)

        self.canvas = tk.Canvas(root, width=800, height=200, bg="#16213e", highlightthickness=0); self.canvas.pack()
        self.res = tk.Label(root, text="", fg="#00fff5", bg="#1a1a2e", font=("Courier", 11, "bold")); self.res.pack()

    def add(self):
        try:
            p = {"id": f"P{self.counter}", "arr": int(self.arr.get()), "burst": int(self.burst.get()), "rem": int(self.burst.get())}
            self.procs.append(p); self.tree.insert("", "end", values=(p["id"], p["burst"], p["arr"]))
            self.counter += 1; [e.delete(0, 'end') for e in [self.arr, self.burst]]; self.burst.focus()
        except: messagebox.showerror("Error", "Invalid Numbers!")

    def reset(self):
        self.procs, self.counter = [], 1
        [self.tree.delete(i) for i in self.tree.get_children()]
        self.canvas.delete("all"); self.res.config(text="")

    def run(self):
        if not self.procs: return
        if self.algo.get() == "Round Robin" and not self.q_e.get(): return messagebox.showwarning("!", "Quantum req!")
        self.canvas.delete("all")
        ps, sched, t = [p.copy() for p in sorted(self.procs, key=lambda x: x['arr'])], [], 0
        
        if self.algo.get() == "FCFS":
            for p in ps: t = max(t, p['arr']); sched.append((p['id'], t, t+p['burst'])); t += p['burst']
        else:
            q, q_list, idx, comp = int(self.q_e.get()), [], 0, 0
            while comp < len(ps):
                while idx < len(ps) and ps[idx]['arr'] <= t: q_list.append(ps[idx]); idx += 1
                if q_list:
                    p = q_list.pop(0); v = min(p['rem'], q); sched.append((p['id'], t, t+v)); t += v; p['rem'] -= v
                    while idx < len(ps) and ps[idx]['arr'] <= t: q_list.append(ps[idx]); idx += 1
                    if p['rem'] > 0: q_list.append(p)
                    else: comp += 1
                else: t = ps[idx]['arr']

        # Dynamic Scaling & Drawing
        total = sched[-1][2]; sc = min(720/total, 35) if total > 0 else 20
        clrs = ["#4ecca3", "#45b3e7", "#ff4b5c", "#facf5a", "#a29bfe"]
        fin = {p[0]: p[2] for p in sched}
        for i, (pid, s, e) in enumerate(sched):
            x, w = 40 + s*sc, (e-s)*sc
            self.canvas.create_rectangle(x, 50, x+w, 100, fill=clrs[int(pid[1:])%5], outline="white")
            self.canvas.create_text(x+w/2, 75, text=pid, font=("Arial", 8, "bold"))
            self.canvas.create_text(x, 120, text=str(s), fill="white", font=("Arial", 7))
            if i == len(sched)-1: self.canvas.create_text(x+w, 120, text=str(e), fill="white")
        
        tat = sum(fin[p['id']] - p['arr'] for p in self.procs) / len(self.procs)
        wt = sum(fin[p['id']] - p['arr'] - p['burst'] for p in self.procs) / len(self.procs)
        self.res.config(text=f"Avg WT: {wt:.2f} | Avg TAT: {tat:.2f} | Total: {total}")

if __name__ == "__main__":
    root = tk.Tk(); app = SchedulerApp(root); root.mainloop()