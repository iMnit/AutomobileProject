import csv
import json
import os
from datetime import datetime
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image
from fpdf import FPDF

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "logo.jpeg")
PAID_STAMP_PATH = os.path.join(BASE_DIR, "paid.png")
UNPAID_STAMP_PATH = os.path.join(BASE_DIR, "unpaid.jpg")
class GarageModel:
    DATA_FILE = os.path.join(BASE_DIR, "garage_jobs.csv")
    SERVICES_FILE = os.path.join(BASE_DIR, "garage_services.json")
    USERS_FILE = os.path.join(BASE_DIR, "garage_users.json")

    HEADERS = [
        "job_id", "customer", "vehicle", "reg_no",
        "service", "cost", "discount", "status", "payment_status",
        "payment_mode", "notes", "date"
    ]

    DEFAULT_USERS = {
        "admin": {"password": "admin123", "role": "Admin"},
        "tech": {"password": "tech123", "role": "Technician"},
        "finance": {"password": "fin123", "role": "Finance"},
    }

    DEFAULT_SERVICES = {
        "Full Ceramic Coating (9H)": 18000,
        "3M Compounding & Polish": 4500,
        "Bi-LED Fog Lamp Upgrade": 8500,
        "Interior Deep Detailing": 3500,
        "General Periodic Service": 6000,
        "PPF Partial Protection": 25000,
    }

    def __init__(self):
        self._init_users()
        self._init_services()
        self._init_storage()

    def _init_users(self):
        if not os.path.exists(self.USERS_FILE):
            with open(self.USERS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.DEFAULT_USERS, f, indent=2)

    def get_users(self):
        with open(self.USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_users(self, users):
        with open(self.USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=2)

    def authenticate(self, username, password):
        users = self.get_users()
        user = users.get(username.strip().lower())
        if user and user["password"] == password:
            return user["role"]
        return None

    def add_or_update_user(self, username, password, role):
        users = self.get_users()
        uname = username.strip().lower()
        users[uname] = {"password": password.strip(), "role": role}
        self._save_users(users)

    def delete_user(self, username):
        users = self.get_users()
        uname = username.strip().lower()
        if uname in users:
            del users[uname]
            self._save_users(users)

    # ---------- SERVICES CATALOG ----------
    def _init_services(self):
        if not os.path.exists(self.SERVICES_FILE):
            with open(self.SERVICES_FILE, "w", encoding="utf-8") as f:
                json.dump(self.DEFAULT_SERVICES, f, indent=2)

    def get_services(self):
        with open(self.SERVICES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_services(self, services):
        with open(self.SERVICES_FILE, "w", encoding="utf-8") as f:
            json.dump(services, f, indent=2)

    def upsert_service(self, name, price):
        services = self.get_services()
        services[name.strip()] = int(price)
        self._save_services(services)

    def delete_service(self, name):
        services = self.get_services()
        if name in services:
            del services[name]
            self._save_services(services)

    def _init_storage(self):
        if not os.path.exists(self.DATA_FILE):
            with open(self.DATA_FILE, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.HEADERS)
                writer.writeheader()
                sample_jobs = [
                    {
                        "job_id": "JOB-1001", "customer": "Rohan Verma",
                        "vehicle": "Toyota Fortuner", "reg_no": "UP-16-AB-4521",
                        "service": "3M Compounding & Polish::4500", "cost": "4500",
                        "discount": "0", "status": "In Progress", "payment_status": "Unpaid",
                        "payment_mode": "-", "notes": "Remove minor bonnet swirls",
                        "date": datetime.now().strftime("%Y-%m-%d")
                    },
                    {
                        "job_id": "JOB-1002", "customer": "Aarav Singh",
                        "vehicle": "Mahindra Thar", "reg_no": "DL-03-CK-8890",
                        "service": "Bi-LED Fog Lamp Upgrade::8500 | Interior Deep Detailing::3500",
                        "cost": "12000", "discount": "0", "status": "Sent to Finance",
                        "payment_status": "Unpaid", "payment_mode": "-",
                        "notes": "Check wiring harness",
                        "date": datetime.now().strftime("%Y-%m-%d")
                    },
                    {
                        "job_id": "JOB-1003", "customer": "Vikram Mehta",
                        "vehicle": "Maruti Suzuki Invicto", "reg_no": "UP-93-XY-1122",
                        "service": "Full Ceramic Coating (9H)::18000", "cost": "18000",
                        "discount": "10", "status": "Completed", "payment_status": "Paid",
                        "payment_mode": "UPI", "notes": "2-day curing completed",
                        "date": datetime.now().strftime("%Y-%m-%d")
                    },
                ]
                writer.writerows(sample_jobs)

    def get_all_jobs(self):
        with open(self.DATA_FILE, mode="r", newline="", encoding="utf-8") as f:
            jobs = list(csv.DictReader(f))
        for j in jobs:
            if not j.get("discount"):
                j["discount"] = "0"
            j.setdefault("payment_status", "Paid" if j.get("status") == "Completed" else "Unpaid")
            j.setdefault("payment_mode", "-")
            j.setdefault("notes", "")
        return jobs

    def _save_all_jobs(self, jobs):
        with open(self.DATA_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.HEADERS)
            writer.writeheader()
            for j in jobs:
                row = {k: j.get(k, "") for k in self.HEADERS}
                writer.writerow(row)

    def add_job(self, customer, vehicle, reg_no, selected_services, notes=""):
        """selected_services: list of (service_name, price) tuples"""
        jobs = self.get_all_jobs()
        next_num = 1001
        if jobs:
            max_id = max(int(j["job_id"].split("-")[1]) for j in jobs)
            next_num = max_id + 1

        service_str = " | ".join(f"{name}::{price}" for name, price in selected_services)
        total_cost = sum(int(price) for _, price in selected_services)

        new_job = {
            "job_id": f"JOB-{next_num}",
            "customer": customer.strip(),
            "vehicle": vehicle.strip(),
            "reg_no": reg_no.strip().upper(),
            "service": service_str,
            "cost": str(total_cost),
            "discount": "0",
            "status": "Pending",
            "payment_status": "Unpaid",
            "payment_mode": "-",
            "notes": notes.strip(),
            "date": datetime.now().strftime("%Y-%m-%d"),
        }
        jobs.append(new_job)
        self._save_all_jobs(jobs)
        return new_job

    @staticmethod
    def parse_services(service_str, fallback_cost=0):
        """Parses 'Name::Price | Name2::Price2' into [(name, price), ...]"""
        items = []
        parts = [p.strip() for p in service_str.split("|") if p.strip()]
        for p in parts:
            if "::" in p:
                name, price = p.rsplit("::", 1)
                items.append((name.strip(), float(price)))
            else:
                items.append((p, float(fallback_cost) / max(len(parts), 1)))
        return items

    def update_status(self, job_id, new_status):
        jobs = self.get_all_jobs()
        for job in jobs:
            if job["job_id"] == job_id:
                job["status"] = new_status
                break
        self._save_all_jobs(jobs)

    def mark_as_paid(self, job_id, payment_mode="UPI", discount_pct=0.0):
        jobs = self.get_all_jobs()
        for job in jobs:
            if job["job_id"] == job_id:
                job["discount"] = str(discount_pct)
                job["payment_status"] = "Paid"
                job["payment_mode"] = payment_mode
                job["status"] = "Completed"
                break
        self._save_all_jobs(jobs)

    def delete_job(self, job_id):
        jobs = [j for j in self.get_all_jobs() if j["job_id"] != job_id]
        self._save_all_jobs(jobs)

    def get_analytics(self):
        jobs = self.get_all_jobs()
        revenue = 0.0
        for j in jobs:
            if j["payment_status"] == "Paid":
                base = float(j["cost"])
                disc = float(j.get("discount", 0) or 0)
                revenue += base * (1 - disc / 100.0)
        return {
            "total": len(jobs),
            "active": sum(1 for j in jobs if j["status"] in ("Pending", "In Progress")),
            "awaiting_finance": sum(1 for j in jobs if j["status"] == "Sent to Finance"),
            "completed": sum(1 for j in jobs if j["status"] == "Completed"),
            "revenue": round(revenue),
        }

    # ---------- PDF INVOICE ----------
    def generate_invoice_pdf(self, job):
        base_cost = float(job["cost"])
        discount_pct = float(job.get("discount", 0) or 0)
        discount_amt = base_cost * (discount_pct / 100.0)
        taxable_amt = base_cost - discount_amt
        gst = taxable_amt * 0.18
        grand_total = taxable_amt + gst
        is_paid = job.get("payment_status") == "Paid"
        pdf_path = os.path.join(BASE_DIR, f"Invoice_{job['job_id']}.pdf")

        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # Header with Logo
        if os.path.exists(LOGO_PATH):
            pdf.image(LOGO_PATH, x=10, y=10, w=28)
            pdf.set_xy(42, 12)
        else:
            pdf.set_xy(10, 12)

        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 10, "Katill Detailers")
        pdf.ln(8)

        pdf.set_x(42 if os.path.exists(LOGO_PATH) else 10)
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 8, "TAX INVOICE (GST)- 27ABCDE1234F1Z5")
        pdf.ln(20)

        pdf.set_draw_color(203, 213, 225)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(8)

        # Metadata
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(35, 8, "Invoice ID:")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(65, 8, job["job_id"])

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(35, 8, "Date:")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 8, datetime.now().strftime("%Y-%m-%d %H:%M"))
        pdf.ln(8)

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(35, 8, "Customer:")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(65, 8, job["customer"])

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(35, 8, "Payment:")
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(16, 185, 129) if is_paid else pdf.set_text_color(239, 68, 68)
        pay_label = f"PAID ({job.get('payment_mode', '-')})" if is_paid else "UNPAID"
        pdf.cell(0, 8, pay_label)
        pdf.set_text_color(15, 23, 42)
        pdf.ln(8)

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(35, 8, "Vehicle:")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 8, f"{job['vehicle']} ({job['reg_no']})")
        pdf.ln(12)

        # Itemized Service Table
        pdf.set_fill_color(15, 23, 42)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(135, 10, "  Service Description", border=1, fill=True)
        pdf.cell(55, 10, "Amount (INR)  ", border=1, align="R", fill=True)
        pdf.ln(10)

        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Helvetica", "", 11)
        for s_name, s_price in self.parse_services(job["service"], base_cost):
            pdf.cell(135, 9, f"  {s_name}", border=1)
            pdf.cell(55, 9, f"Rs. {s_price:,.2f}  ", border=1, align="R")
            pdf.ln(9)

        # Subtotal
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(135, 9, "  Subtotal", border=1)
        pdf.cell(55, 9, f"Rs. {base_cost:,.2f}  ", border=1, align="R")
        pdf.ln(9)

        # Discount Row (only if Finance applied a discount)
        if discount_pct > 0:
            pdf.set_text_color(16, 185, 129)
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(135, 9, f"  Finance Discount ({discount_pct:g}%)", border=1)
            pdf.cell(55, 9, f"- Rs. {discount_amt:,.2f}  ", border=1, align="R")
            pdf.ln(9)
            pdf.set_text_color(15, 23, 42)

        # GST
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(135, 9, "  GST (18%)", border=1)
        pdf.cell(55, 9, f"Rs. {gst:,.2f}  ", border=1, align="R")
        pdf.ln(9)

        # Grand Total
        pdf.set_fill_color(241, 245, 249)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(135, 12, "  GRAND TOTAL", border=1, fill=True)
        pdf.cell(55, 12, f"Rs. {grand_total:,.2f}  ", border=1, align="R", fill=True)
        pdf.ln(14)

        if job.get("notes"):
            pdf.set_font("Helvetica", "I", 10)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(0, 8, f"Notes: {job['notes']}")
            pdf.ln(10)

        # Paid / Unpaid Stamp
        stamp_path = PAID_STAMP_PATH if is_paid else UNPAID_STAMP_PATH
        if os.path.exists(stamp_path):
            pdf.image(stamp_path, x=140, y=pdf.get_y(), w=48)
            pdf.ln(42)
        else:
            pdf.ln(10)

        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 8, "Thank you for trusting our workshop! This is a computer-generated invoice.", align="C")

        pdf.output(pdf_path)
        os.startfile(pdf_path)
        return pdf_path


# ==========================================
# 2. VIEW & CONTROLLER (CustomTkinter UI)
# ==========================================
class GarageERPApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.model = GarageModel()
        self.current_user = None
        self.current_role = None

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.title("Katill Detailers | Garage ERP Manager")
        self.geometry("1180x680")
        self.minsize(1000, 600)

        self.logo_large = self._load_logo((90, 90))
        self.logo_small = self._load_logo((65, 65))

        self.show_login_screen()

    def _load_logo(self, size):
        if os.path.exists(LOGO_PATH):
            img = Image.open(LOGO_PATH)
            return ctk.CTkImage(light_image=img, dark_image=img, size=size)
        return None

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    # ---------- LOGIN SCREEN ----------
    def show_login_screen(self):
        self.clear_window()
        frame = ctk.CTkFrame(self, width=400, corner_radius=15)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        if self.logo_large:
            ctk.CTkLabel(frame, image=self.logo_large, text="").pack(pady=(25, 5))

        ctk.CTkLabel(frame, text="KATILL DETAILERS", font=("Segoe UI", 24, "bold")).pack(
            pady=(5 if self.logo_large else 30, 5)
        )
        ctk.CTkLabel(frame, text="Role-Based Access Control Login", text_color="gray").pack(pady=(0, 20))

        self.user_entry = ctk.CTkEntry(
            frame, placeholder_text="Username (admin / tech / finance)", width=280, height=38
        )
        self.user_entry.pack(pady=8, padx=40)

        self.pass_entry = ctk.CTkEntry(
            frame, placeholder_text="Password", show="*", width=280, height=38
        )
        self.pass_entry.pack(pady=8, padx=40)
        self.pass_entry.bind("<Return>", lambda _: self.handle_login())

        ctk.CTkButton(
            frame, text="Sign In", width=280, height=40, font=("Segoe UI", 14, "bold"),
            command=self.handle_login
        ).pack(pady=(18, 10))

        ctk.CTkLabel(
            frame,
            text="Default Logins:\nAdmin: admin / admin123\nTechnician: tech / tech123\nFinance: finance / fin123",
            font=("Consolas", 11), text_color="#94A3B8"
        ).pack(pady=(8, 22))

    def handle_login(self):
        uname = self.user_entry.get().strip().lower()
        role = self.model.authenticate(uname, self.pass_entry.get())
        if role:
            self.current_user = uname
            self.current_role = role
            self.build_main_layout()
        else:
            messagebox.showerror("Access Denied", "Invalid username or password.")

    # ---------- MAIN LAYOUT ----------
    def build_main_layout(self):
        self.clear_window()
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self, width=230, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(9, weight=1)

        row_idx = 0
        if self.logo_small:
            ctk.CTkLabel(sidebar, image=self.logo_small, text="").grid(
                row=row_idx, column=0, padx=20, pady=(20, 5)
            )
            row_idx += 1

        ctk.CTkLabel(sidebar, text="KATILL DETAILERS", font=("Segoe UI", 18, "bold")).grid(
            row=row_idx, column=0, padx=20, pady=(5 if self.logo_small else 25, 2)
        )
        row_idx += 1

        role_colors = {"Admin": "#10B981", "Technician": "#3B82F6", "Finance": "#F59E0B"}
        ctk.CTkLabel(
            sidebar, text=f"{self.current_user} ({self.current_role})",
            text_color=role_colors.get(self.current_role, "#FFFFFF"),
            font=("Segoe UI", 13, "bold")
        ).grid(row=row_idx, column=0, padx=20, pady=(0, 18))
        row_idx += 1

        ctk.CTkButton(
            sidebar, text="Dashboard & KPIs", height=38, command=self.show_dashboard_view
        ).grid(row=row_idx, column=0, padx=20, pady=6, sticky="ew")
        row_idx += 1

        jobs_btn_text = "Finance Billing Queue" if self.current_role == "Finance" else "Service Job Cards"
        ctk.CTkButton(
            sidebar, text=jobs_btn_text, height=38, command=self.show_jobs_view
        ).grid(row=row_idx, column=0, padx=20, pady=6, sticky="ew")
        row_idx += 1

        if self.current_role in ("Admin", "Technician"):
            ctk.CTkButton(
                sidebar, text="+ New Booking", height=38, fg_color="#10B981", hover_color="#059669",
                command=self.show_new_booking_view
            ).grid(row=row_idx, column=0, padx=20, pady=6, sticky="ew")
            row_idx += 1

        # Admin-only controls
        if self.current_role == "Admin":
            ctk.CTkButton(
                sidebar, text="Manage Services & Prices", height=38, fg_color="#6366F1", hover_color="#4F46E5",
                command=self.show_services_admin_view
            ).grid(row=row_idx, column=0, padx=20, pady=6, sticky="ew")
            row_idx += 1

            ctk.CTkButton(
                sidebar, text="User Access Control", height=38, fg_color="#8B5CF6", hover_color="#7C3AED",
                command=self.show_users_admin_view
            ).grid(row=row_idx, column=0, padx=20, pady=6, sticky="ew")
            row_idx += 1

        ctk.CTkButton(
            sidebar, text="Logout", height=36, fg_color="#EF4444", hover_color="#DC2626",
            command=self.show_login_screen
        ).grid(row=10, column=0, padx=20, pady=20, sticky="ew")

        self.content = ctk.CTkFrame(self, corner_radius=10, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.show_dashboard_view()

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # ---------- VIEW 1: DASHBOARD ----------
    def show_dashboard_view(self):
        self.clear_content()
        stats = self.model.get_analytics()

        ctk.CTkLabel(
            self.content, text="Workshop Analytics Overview", font=("Segoe UI", 24, "bold")
        ).pack(anchor="w", pady=(0, 20))

        kpi_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        kpi_frame.pack(fill="x", pady=10)
        kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        cards = [
            ("Active in Bay", str(stats["active"]), "#3B82F6"),
            ("Awaiting Finance", str(stats["awaiting_finance"]), "#F59E0B"),
            ("Completed & Paid", str(stats["completed"]), "#10B981"),
        ]

        if self.current_role in ("Admin", "Finance"):
            cards.append(("Net Collected Revenue", f"₹{stats['revenue']:,}", "#8B5CF6"))
        else:
            cards.append(("Revenue Data", "Restricted", "#64748B"))

        for idx, (title, value, color) in enumerate(cards):
            card = ctk.CTkFrame(kpi_frame, corner_radius=12, border_width=2, border_color=color)
            card.grid(row=0, column=idx, padx=8, pady=5, sticky="nsew")
            ctk.CTkLabel(card, text=title, font=("Segoe UI", 13), text_color="#CBD5E1").pack(pady=(15, 5))
            ctk.CTkLabel(card, text=value, font=("Segoe UI", 24, "bold"), text_color=color).pack(pady=(0, 15))

        ctk.CTkLabel(
            self.content, text="Recent Workshop Queue", font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", pady=(25, 10))

        recent_box = ctk.CTkScrollableFrame(self.content, height=320)
        recent_box.pack(fill="both", expand=True)

        for job in reversed(self.model.get_all_jobs()):
            row = ctk.CTkFrame(recent_box, corner_radius=8)
            row.pack(fill="x", pady=4, padx=5)
            service_names = ", ".join(n for n, _ in self.model.parse_services(job["service"], job["cost"]))
            info = f"{job['job_id']}  |  {job['vehicle']} ({job['reg_no']})  —  {service_names}"
            ctk.CTkLabel(row, text=info, font=("Segoe UI", 13)).pack(side="left", padx=15, pady=10)

            badge_text = f"{job['status']} ({job['payment_status']})"
            badge_color = "#10B981" if job["status"] == "Completed" else "#F59E0B"
            ctk.CTkLabel(
                row, text=badge_text, font=("Segoe UI", 12, "bold"), text_color=badge_color
            ).pack(side="right", padx=15)

    # ---------- VIEW 2: JOB CARDS WITH SEARCH, FILTER & FINANCE DISCOUNT ----------
    def show_jobs_view(self):
        self.clear_content()
        title = "Finance Billing Queue" if self.current_role == "Finance" else "Active Service Job Cards"
        ctk.CTkLabel(self.content, text=title, font=("Segoe UI", 24, "bold")).pack(anchor="w", pady=(0, 12))

        filter_bar = ctk.CTkFrame(self.content, fg_color="transparent")
        filter_bar.pack(fill="x", pady=(0, 12))

        self.search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(
            filter_bar, textvariable=self.search_var,
            placeholder_text="Search by Job ID, Customer, Vehicle, or Reg No...", width=360, height=36
        )
        search_entry.pack(side="left", padx=(0, 10))
        search_entry.bind("<KeyRelease>", lambda _: self._render_job_cards())

        self.status_filter_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(
            filter_bar,
            values=["All", "Pending", "In Progress", "Sent to Finance", "Completed"],
            variable=self.status_filter_var, width=160, height=36,
            command=lambda _: self._render_job_cards()
        ).pack(side="left")

        self.jobs_scroll = ctk.CTkScrollableFrame(self.content)
        self.jobs_scroll.pack(fill="both", expand=True)
        self._render_job_cards()

    def _render_job_cards(self):
        for w in self.jobs_scroll.winfo_children():
            w.destroy()

        query = self.search_var.get().strip().lower()
        status_filter = self.status_filter_var.get()

        jobs = self.model.get_all_jobs()
        filtered = []
        for j in reversed(jobs):
            if status_filter != "All" and j["status"] != status_filter:
                continue
            haystack = f"{j['job_id']} {j['customer']} {j['vehicle']} {j['reg_no']}".lower()
            if query and query not in haystack:
                continue
            filtered.append(j)

        if not filtered:
            ctk.CTkLabel(self.jobs_scroll, text="No matching job cards found.", text_color="gray").pack(pady=40)
            return

        for job in filtered:
            card = ctk.CTkFrame(self.jobs_scroll, corner_radius=10)
            card.pack(fill="x", pady=6, padx=5)

            left = ctk.CTkFrame(card, fg_color="transparent")
            left.pack(side="left", padx=15, pady=12)

            ctk.CTkLabel(
                left,
                text=f"{job['job_id']} — {job['vehicle']} ({job['reg_no']})",
                font=("Segoe UI", 15, "bold")
            ).pack(anchor="w")

            services_list = ", ".join(n for n, _ in self.model.parse_services(job["service"], job["cost"]))
            ctk.CTkLabel(
                left, text=f"Services: {services_list}", font=("Segoe UI", 12), text_color="#CBD5E1"
            ).pack(anchor="w")

            disc_val = float(job.get("discount", 0) or 0)
            disc_text = f"  |  Disc: {disc_val:g}%" if disc_val > 0 else ""
            meta = (
                f"Owner: {job['customer']}  |  Base: ₹{int(job['cost']):,}{disc_text}  |  "
                f"Status: {job['status']} ({job['payment_status']})"
            )
            if job.get("payment_mode") and job["payment_mode"] != "-":
                meta += f" via {job['payment_mode']}"
            ctk.CTkLabel(left, text=meta, font=("Segoe UI", 12), text_color="#94A3B8").pack(anchor="w")

            if job.get("notes"):
                ctk.CTkLabel(
                    left, text=f"Note: {job['notes']}", font=("Segoe UI", 11, "italic"), text_color="#64748B"
                ).pack(anchor="w")

            right = ctk.CTkFrame(card, fg_color="transparent")
            right.pack(side="right", padx=15, pady=12)

            # ---- ROLE-BASED ACTIONS ----
            if self.current_role == "Technician":
                if job["status"] in ("Pending", "In Progress"):
                    ctk.CTkButton(
                        right, text="Transfer to Finance", width=140,
                        fg_color="#F59E0B", hover_color="#D97706", text_color="#000000",
                        command=lambda jid=job["job_id"]: self.handle_transfer_to_finance(jid)
                    ).pack(side="left", padx=5)
                else:
                    ctk.CTkLabel(
                        right, text=job["status"], font=("Segoe UI", 12, "bold"),
                        text_color="#10B981" if job["status"] == "Completed" else "#F59E0B"
                    ).pack(side="left", padx=10)

            elif self.current_role == "Finance":
                if job["payment_status"] != "Paid":
                    disc_entry = ctk.CTkEntry(right, placeholder_text="Disc %", width=65)
                    disc_entry.insert(0, "0")
                    disc_entry.pack(side="left", padx=4)

                    mode_var = ctk.StringVar(value="UPI")
                    ctk.CTkOptionMenu(
                        right, values=["UPI", "Cash", "Card"], variable=mode_var, width=82
                    ).pack(side="left", padx=4)

                    ctk.CTkButton(
                        right, text="Mark Paid", width=92,
                        fg_color="#10B981", hover_color="#059669",
                        command=lambda j=job, mv=mode_var, de=disc_entry: self.handle_mark_paid(j, mv.get(), de.get())
                    ).pack(side="left", padx=4)
                else:
                    ctk.CTkLabel(
                        right, text="PAID & COMPLETED", font=("Segoe UI", 12, "bold"),
                        text_color="#10B981"
                    ).pack(side="left", padx=10)

            elif self.current_role == "Admin":
                ctk.CTkLabel(
                    right, text=job["status"], font=("Segoe UI", 12, "bold"),
                    text_color="#10B981" if job["status"] == "Completed" else "#F59E0B"
                ).pack(side="left", padx=8)

            ctk.CTkButton(
                right, text="PDF Invoice", width=95, fg_color="#3B82F6",
                command=lambda j=job: self.handle_invoice(j)
            ).pack(side="left", padx=5)

            if self.current_role == "Admin":
                ctk.CTkButton(
                    right, text="Delete", width=65, fg_color="#EF4444", hover_color="#DC2626",
                    command=lambda jid=job["job_id"]: self.handle_delete(jid)
                ).pack(side="left", padx=5)

    def handle_transfer_to_finance(self, job_id):
        self.model.update_status(job_id, "Sent to Finance")
        messagebox.showinfo("Transferred", f"{job_id} transferred to Finance Department.")
        self._render_job_cards()

    def handle_mark_paid(self, job, payment_mode, discount_str):
        try:
            discount_pct = float(discount_str.strip() or "0")
            if not (0 <= discount_pct <= 100):
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Discount", "Enter a valid discount percentage between 0 and 100.")
            return

        base = float(job["cost"])
        discounted = base * (1 - discount_pct / 100.0)
        final_with_gst = discounted * 1.18

        msg = (
            f"Job: {job['job_id']}\n"
            f"Base Amount: ₹{base:,.2f}\n"
            f"Discount: {discount_pct:g}%\n"
            f"Final Payable (incl. 18% GST): ₹{final_with_gst:,.2f}\n"
            f"Payment Mode: {payment_mode}\n\n"
            "Mark this job as PAID and COMPLETED?"
        )
        if messagebox.askyesno("Confirm Payment", msg):
            self.model.mark_as_paid(job["job_id"], payment_mode, discount_pct)
            messagebox.showinfo(
                "Payment Confirmed",
                f"{job['job_id']} marked PAID ({payment_mode}, {discount_pct:g}% disc) and COMPLETED."
            )
            self._render_job_cards()

    def handle_invoice(self, job):
        try:
            self.model.generate_invoice_pdf(job)
        except Exception as e:
            messagebox.showerror("PDF Error", f"Could not generate PDF:\n{e}")

    def handle_delete(self, job_id):
        if messagebox.askyesno("Confirm Delete", f"Permanently delete {job_id}?"):
            self.model.delete_job(job_id)
            self._render_job_cards()

    # ---------- VIEW 3: NEW BOOKING (MULTI-SERVICE) ----------
    def show_new_booking_view(self):
        self.clear_content()
        ctk.CTkLabel(
            self.content, text="Create New Vehicle Job Card", font=("Segoe UI", 24, "bold")
        ).pack(anchor="w", pady=(0, 15))

        container = ctk.CTkFrame(self.content, fg_color="transparent")
        container.pack(fill="both", expand=True)
        container.grid_columnconfigure(0, weight=1)
        container.grid_columnconfigure(1, weight=1)
        container.grid_rowconfigure(0, weight=1)

        left_form = ctk.CTkFrame(container, corner_radius=12)
        left_form.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=5)

        self.cust_entry = self._add_field(left_form, "Customer Name", "e.g., Daksh Kumar")
        self.veh_entry = self._add_field(left_form, "Vehicle Make & Model", "e.g., Toyota Fortuner Leader Edition")
        self.reg_entry = self._add_field(left_form, "Registration Number", "e.g., UP-93-AB-1234")
        self.notes_entry = self._add_field(left_form, "Technician Notes (Optional)", "e.g., Check front bumper scratch")

        self.live_total_label = ctk.CTkLabel(
            left_form, text="Selected Total: ₹0  (+18% GST: ₹0)",
            font=("Segoe UI", 15, "bold"), text_color="#10B981"
        )
        self.live_total_label.pack(anchor="w", padx=25, pady=(18, 10))

        ctk.CTkButton(
            left_form, text="Create Job Card", width=220, height=42,
            fg_color="#10B981", hover_color="#059669", font=("Segoe UI", 14, "bold"),
            command=self.handle_create_booking
        ).pack(anchor="w", padx=25, pady=(5, 25))

        right_panel = ctk.CTkFrame(container, corner_radius=12)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=5)

        ctk.CTkLabel(
            right_panel, text="Select Services (Multiple Allowed)", font=("Segoe UI", 15, "bold")
        ).pack(anchor="w", padx=20, pady=(18, 10))

        svc_scroll = ctk.CTkScrollableFrame(right_panel)
        svc_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.service_vars = {}
        for name, price in self.model.get_services().items():
            var = ctk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(
                svc_scroll,
                text=f"{name}  —  ₹{int(price):,}",
                variable=var,
                font=("Segoe UI", 13),
                command=self._update_live_total
            )
            cb.pack(anchor="w", pady=7, padx=10)
            self.service_vars[name] = (var, int(price))

    def _update_live_total(self):
        subtotal = sum(price for var, price in self.service_vars.values() if var.get())
        grand = subtotal * 1.18
        self.live_total_label.configure(
            text=f"Selected Total: ₹{subtotal:,}  (With 18% GST: ₹{grand:,.2f})"
        )

    def _add_field(self, parent, label_text, placeholder):
        ctk.CTkLabel(parent, text=label_text, font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=25, pady=(12, 4))
        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, width=340, height=36)
        entry.pack(anchor="w", padx=25)
        return entry

    def handle_create_booking(self):
        customer = self.cust_entry.get()
        vehicle = self.veh_entry.get()
        reg_no = self.reg_entry.get()
        notes = self.notes_entry.get()

        selected = [(name, price) for name, (var, price) in self.service_vars.items() if var.get()]

        if not (customer.strip() and vehicle.strip() and reg_no.strip()):
            messagebox.showwarning("Missing Info", "Please fill in customer, vehicle, and registration number.")
            return
        if not selected:
            messagebox.showwarning("No Service Selected", "Please select at least one service.")
            return

        new_job = self.model.add_job(customer, vehicle, reg_no, selected, notes)
        messagebox.showinfo("Booking Confirmed", f"Created {new_job['job_id']} with {len(selected)} service(s).")
        self.show_jobs_view()

    # ---------- VIEW 4: ADMIN SERVICE & PRICE MANAGER ----------
    def show_services_admin_view(self):
        self.clear_content()
        ctk.CTkLabel(
            self.content, text="Manage Services & Pricing (Admin)", font=("Segoe UI", 24, "bold")
        ).pack(anchor="w", pady=(0, 15))

        add_bar = ctk.CTkFrame(self.content, corner_radius=10)
        add_bar.pack(fill="x", pady=(0, 15))

        self.new_svc_name = ctk.CTkEntry(add_bar, placeholder_text="Service Name", width=300, height=36)
        self.new_svc_name.pack(side="left", padx=15, pady=15)

        self.new_svc_price = ctk.CTkEntry(add_bar, placeholder_text="Price (INR)", width=140, height=36)
        self.new_svc_price.pack(side="left", padx=(0, 15), pady=15)

        ctk.CTkButton(
            add_bar, text="+ Add / Update Service", height=36, fg_color="#10B981", hover_color="#059669",
            command=self.handle_add_service
        ).pack(side="left", padx=(0, 15))

        scroll = ctk.CTkScrollableFrame(self.content)
        scroll.pack(fill="both", expand=True)

        for name, price in self.model.get_services().items():
            row = ctk.CTkFrame(scroll, corner_radius=8)
            row.pack(fill="x", pady=5, padx=5)

            ctk.CTkLabel(row, text=name, font=("Segoe UI", 14, "bold")).pack(side="left", padx=15, pady=12)

            right = ctk.CTkFrame(row, fg_color="transparent")
            right.pack(side="right", padx=15, pady=8)

            price_entry = ctk.CTkEntry(right, width=100, height=32)
            price_entry.insert(0, str(price))
            price_entry.pack(side="left", padx=6)

            ctk.CTkButton(
                right, text="Update Price", width=100, height=32, fg_color="#3B82F6",
                command=lambda n=name, pe=price_entry: self.handle_update_price(n, pe.get())

            ).pack(side="left", padx=4)

            ctk.CTkButton(
                right, text="Remove", width=75, height=32, fg_color="#EF4444", hover_color="#DC2626",
                command=lambda n=name: self.handle_delete_service(n)
            ).pack(side="left", padx=4)

    def handle_add_service(self):
        name = self.new_svc_name.get().strip()
        price_str = self.new_svc_price.get().strip()
        if not name or not price_str.isdigit():
            messagebox.showwarning("Invalid Input", "Enter a valid service name and numeric price.")
            return
        self.model.upsert_service(name, int(price_str))
        self.show_services_admin_view()

    def handle_update_price(self, name, new_price_str):
        if not new_price_str.strip().isdigit():
            messagebox.showwarning("Invalid Price", "Price must be a whole number.")
            return
        self.model.upsert_service(name, int(new_price_str.strip()))
        messagebox.showinfo("Updated", f"Price for '{name}' updated to ₹{int(new_price_str):,}.")
        self.show_services_admin_view()

    def handle_delete_service(self, name):
        if messagebox.askyesno("Remove Service", f"Remove '{name}' from catalog?"):
            self.model.delete_service(name)
            self.show_services_admin_view()

    # ---------- VIEW 5: ADMIN USER ACCESS CONTROL ----------
    def show_users_admin_view(self):
        self.clear_content()
        ctk.CTkLabel(
            self.content, text="User Access Control (Admin Only)", font=("Segoe UI", 24, "bold")
        ).pack(anchor="w", pady=(0, 15))

        add_bar = ctk.CTkFrame(self.content, corner_radius=10)
        add_bar.pack(fill="x", pady=(0, 15))

        self.new_u_name = ctk.CTkEntry(add_bar, placeholder_text="Username", width=180, height=36)
        self.new_u_name.pack(side="left", padx=(15, 8), pady=15)

        self.new_u_pass = ctk.CTkEntry(add_bar, placeholder_text="Password", width=180, height=36)
        self.new_u_pass.pack(side="left", padx=8, pady=15)

        self.new_u_role = ctk.StringVar(value="Technician")
        ctk.CTkOptionMenu(
            add_bar, values=["Technician", "Finance", "Admin"], variable=self.new_u_role, width=130, height=36
        ).pack(side="left", padx=8, pady=15)

        ctk.CTkButton(
            add_bar, text="+ Grant Access", height=36, fg_color="#10B981", hover_color="#059669",
            command=self.handle_add_user
        ).pack(side="left", padx=10)

        scroll = ctk.CTkScrollableFrame(self.content)
        scroll.pack(fill="both", expand=True)

        for uname, info in self.model.get_users().items():
            row = ctk.CTkFrame(scroll, corner_radius=8)
            row.pack(fill="x", pady=5, padx=5)

            ctk.CTkLabel(
                row, text=f"{uname}   —   Role: {info['role']}", font=("Segoe UI", 14, "bold")
            ).pack(side="left", padx=15, pady=12)

            if uname != self.current_user:
                ctk.CTkButton(
                    row, text="Revoke Access", width=115, height=32,
                    fg_color="#EF4444", hover_color="#DC2626",
                    command=lambda u=uname: self.handle_delete_user(u)
                ).pack(side="right", padx=15)
            else:
                ctk.CTkLabel(row, text="(Current Admin)", text_color="#10B981").pack(side="right", padx=15)

    def handle_add_user(self):
        uname = self.new_u_name.get().strip().lower()
        pwd = self.new_u_pass.get().strip()
        role = self.new_u_role.get()
        if not uname or not pwd:
            messagebox.showwarning("Missing Info", "Enter both username and password.")
            return
        self.model.add_or_update_user(uname, pwd, role)
        messagebox.showinfo("Access Granted", f"User '{uname}' granted {role} access.")
        self.show_users_admin_view()

    def handle_delete_user(self, uname):
        if messagebox.askyesno("Revoke Access", f"Revoke login access for '{uname}'?"):
            self.model.delete_user(uname)
            self.show_users_admin_view()


if __name__ == "__main__":
    app = GarageERPApp()
    app.mainloop()