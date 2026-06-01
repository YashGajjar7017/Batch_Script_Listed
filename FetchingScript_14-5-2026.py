# =========================================================
# ADVANCED DUAL API VALIDATOR
# =========================================================
#
# FEATURES
#
# ✅ Multi-day automation (last N days)
# ✅ Dynamic VD retry handling
# ✅ 4XX auto VD switching
# ✅ Side-by-side API response viewer
# ✅ GET/POST secondary API
# ✅ Dynamic JSON body editor
# ✅ Full request/response debugging
# ✅ Organized folder structure
# ✅ Live logging
# ✅ Stop button
# ✅ Response validation
# ✅ Per-day folders
# ✅ Per-offset JSON storage
# ✅ CSV export
# ✅ Real JSON forwarding
#
# =========================================================

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
import json
import threading
import time
import os
import csv
from datetime import datetime, timedelta

# =========================================================
# CONFIG
# =========================================================

PRIMARY_API = (
    "http://192.168.4.1/api/history?"
    "day={day}&vd={vd}&offset={id}&limit=96"
)

SECONDARY_API = (
    "http://192.168.4.1:85/data.html"
)

VD_ARRAY = [5, 6, 7, 8, 9, 10]

START_ID = 0
END_ID = 200
STEP = 5

SUCCESS_DELAY = 3
ERROR_DELAY = 10

LAST_N_DAYS = 15

ROOT_FOLDER = "API_VALIDATOR_OUTPUT"

# =========================================================
# GLOBALS
# =========================================================

running = False
stop_requested = False

os.makedirs(ROOT_FOLDER, exist_ok=True)

# =========================================================
# GUI
# =========================================================

root = tk.Tk()
root.title("Advanced Dual API Validator")
root.geometry("2100x1200")

# =========================================================
# CONFIG FRAME
# =========================================================

config_frame = ttk.LabelFrame(
    root,
    text="CONFIGURATION"
)

config_frame.pack(
    fill="x",
    padx=10,
    pady=5
)

# =========================================================
# TOKEN
# =========================================================

ttk.Label(
    config_frame,
    text="Bearer Token"
).grid(row=0, column=0, padx=5, pady=5)

token_entry = ttk.Entry(
    config_frame,
    width=120,
    show="*"
)

token_entry.grid(
    row=0,
    column=1,
    padx=5,
    pady=5
)

# =========================================================
# PRIMARY API
# =========================================================

ttk.Label(
    config_frame,
    text="Primary API"
).grid(row=1, column=0, padx=5, pady=5)

primary_api_entry = ttk.Entry(
    config_frame,
    width=160
)

primary_api_entry.grid(
    row=1,
    column=1,
    padx=5,
    pady=5
)

primary_api_entry.insert(0, PRIMARY_API)

# =========================================================
# SECONDARY API
# =========================================================

ttk.Label(
    config_frame,
    text="Secondary API"
).grid(row=2, column=0, padx=5, pady=5)

secondary_api_entry = ttk.Entry(
    config_frame,
    width=160
)

secondary_api_entry.grid(
    row=2,
    column=1,
    padx=5,
    pady=5
)

secondary_api_entry.insert(0, SECONDARY_API)

# =========================================================
# METHOD
# =========================================================

ttk.Label(
    config_frame,
    text="Secondary Method"
).grid(row=3, column=0, padx=5, pady=5)

method_var = tk.StringVar()
method_var.set("POST")

method_combo = ttk.Combobox(
    config_frame,
    textvariable=method_var,
    values=["GET", "POST"],
    width=20
)

method_combo.grid(
    row=3,
    column=1,
    sticky="w",
    padx=5,
    pady=5
)

# =========================================================
# LAST DAYS
# =========================================================

ttk.Label(
    config_frame,
    text="Last N Days"
).grid(row=4, column=0, padx=5, pady=5)

days_entry = ttk.Entry(
    config_frame,
    width=20
)

days_entry.grid(
    row=4,
    column=1,
    sticky="w",
    padx=5,
    pady=5
)

days_entry.insert(0, str(LAST_N_DAYS))

# =========================================================
# BODY EDITOR
# =========================================================

body_frame = ttk.LabelFrame(
    root,
    text="SECONDARY API BODY TEMPLATE"
)

body_frame.pack(
    fill="x",
    padx=10,
    pady=5
)

body_editor = scrolledtext.ScrolledText(
    body_frame,
    height=10,
    font=("Consolas", 10)
)

body_editor.pack(fill="x", padx=5, pady=5)

# =========================================================
# DEFAULT BODY
# =========================================================

default_body = {
    "type":"file",
    "cmd":"read",
    "name":"vd/26050105.csv"
}

body_editor.insert(
    tk.END,
    json.dumps(default_body, indent=2)
)

# =========================================================
# BUTTONS
# =========================================================

button_frame = ttk.Frame(root)
button_frame.pack(fill="x", padx=10, pady=5)

start_btn = ttk.Button(
    button_frame,
    text="START"
)

start_btn.pack(side="left", padx=5)

stop_btn = ttk.Button(
    button_frame,
    text="STOP"
)

stop_btn.pack(side="left", padx=5)

# =========================================================
# MAIN SPLIT VIEW
# =========================================================

split_frame = ttk.Frame(root)
split_frame.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=5
)

# =========================================================
# LEFT PANEL
# =========================================================

left_panel = ttk.LabelFrame(
    split_frame,
    text="PRIMARY API RESPONSE"
)

left_panel.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

primary_output = scrolledtext.ScrolledText(
    left_panel,
    wrap=tk.WORD,
    font=("Consolas", 10)
)

primary_output.pack(fill="both", expand=True)

# =========================================================
# RIGHT PANEL
# =========================================================

right_panel = ttk.LabelFrame(
    split_frame,
    text="SECONDARY API RESPONSE"
)

right_panel.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

secondary_output = scrolledtext.ScrolledText(
    right_panel,
    wrap=tk.WORD,
    font=("Consolas", 10)
)

secondary_output.pack(fill="both", expand=True)

# =========================================================
# HELPERS
# =========================================================

def log_primary(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    msg = f"[{timestamp}] {message}\n\n"

    primary_output.insert(tk.END, msg)

    primary_output.see(tk.END)

    print(msg)


def log_secondary(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    msg = f"[{timestamp}] {message}\n\n"

    secondary_output.insert(tk.END, msg)

    secondary_output.see(tk.END)

    print(msg)


# =========================================================
# GENERATE DAYS
# =========================================================

def generate_last_days(days):

    dates = []

    for i in range(days):

        day = (
            datetime.now() - timedelta(days=i)
        ).strftime("%Y-%m-%d")

        dates.append(day)

    return dates


# =========================================================
# CREATE FOLDERS
# =========================================================

def create_day_folders(day):

    base = os.path.join(
        ROOT_FOLDER,
        day
    )

    folders = {
        "base": base,
        "primary": os.path.join(base, "PRIMARY"),
        "secondary": os.path.join(base, "SECONDARY"),
        "validation": os.path.join(base, "VALIDATION"),
        "csv": os.path.join(base, "CSV"),
        "logs": os.path.join(base, "LOGS")
    }

    for folder in folders.values():
        os.makedirs(folder, exist_ok=True)

    return folders


# =========================================================
# FETCH PRIMARY
# =========================================================

def fetch_primary(
    api_url,
    headers,
    day,
    request_id
):

    for vd in VD_ARRAY:

        try:

            url = api_url.format(
                day=day,
                id=request_id,
                vd=vd
            )

            log_primary(
                f"TRYING VD={vd}\nURL={url}"
            )

            response = requests.get(
                url,
                headers=headers,
                timeout=15
            )

            try:
                data = response.json()
            except:
                data = response.text

            # =================================================
            # RETRY IF 4XX
            # =================================================

            if 400 <= response.status_code <= 499:

                log_primary(
                    f"4XX DETECTED -> SWITCH VD"
                )

                continue

            return {
                "status": response.status_code,
                "data": data,
                "vd": vd,
                "url": url
            }

        except Exception as e:

            log_primary(f"ERROR : {str(e)}")

    return {
        "status": 0,
        "data": "ALL VD FAILED",
        "vd": None,
        "url": None
    }


# =========================================================
# BUILD BODY
# =========================================================

def build_secondary_body(
    primary_result,
    request_id,
    day
):

    try:

        body_template = json.loads(
            body_editor.get("1.0", tk.END)
        )

    except Exception as e:

        messagebox.showerror(
            "BODY JSON ERROR",
            str(e)
        )

        return {}

    # =================================================
    # REAL JSON INJECTION
    # =================================================

    body_template["primary_response"] = (
        primary_result["data"]
    )

    body_template["offset"] = request_id

    body_template["date"] = day

    body_template["vd"] = (
        primary_result["vd"]
    )

    body_template["status"] = (
        primary_result["status"]
    )

    return body_template


# =========================================================
# SECONDARY API
# =========================================================

def call_secondary_api(
    api_url,
    headers,
    body
):

    method = method_var.get()

    try:

        # =============================================
        # DEBUG BODY
        # =============================================

        log_secondary(
            "SENDING BODY:\n" +
            json.dumps(
                body,
                indent=2,
                ensure_ascii=False
            )
        )

        # =============================================
        # POST
        # =============================================

        if method == "POST":

            response = requests.post(
                api_url,
                headers={
                    **headers,
                    "Content-Type":
                        "application/json",
                    "Accept":
                        "application/json"
                },
                json=body,
                timeout=15
            )

        # =============================================
        # GET
        # =============================================

        else:

            response = requests.get(
                api_url,
                headers=headers,
                params=body,
                timeout=15
            )

        # =============================================
        # RESPONSE PARSE
        # =============================================

        try:
            data = response.json()
        except:
            data = response.text

        # =============================================
        # DEBUG RESPONSE
        # =============================================

        log_secondary(
            f"STATUS : {response.status_code}\n"
            f"HEADERS : "
            f"{dict(response.headers)}\n\n"
            f"TEXT :\n{response.text}"
        )

        return {
            "status": response.status_code,
            "data": data
        }

    except Exception as e:

        log_secondary(f"ERROR : {str(e)}")

        return {
            "status": 0,
            "data": str(e)
        }


# =========================================================
# STOP
# =========================================================

def stop_fetch():

    global stop_requested

    stop_requested = True

    log_primary("STOP REQUESTED")

    log_secondary("STOP REQUESTED")


# =========================================================
# MAIN PROCESS
# =========================================================

def process():

    global running
    global stop_requested

    if running:
        return

    running = True
    stop_requested = False

    token = token_entry.get().strip()

    if not token:

        messagebox.showerror(
            "ERROR",
            "Bearer Token Required"
        )

        running = False

        return

    headers = {
        "Authorization": f"Bearer {token}"
    }

    primary_api = primary_api_entry.get().strip()

    secondary_api = (
        secondary_api_entry.get().strip()
    )

    try:

        total_days = int(
            days_entry.get().strip()
        )

    except:

        total_days = LAST_N_DAYS

    dates = generate_last_days(total_days)

    try:

        for day in dates:

            if stop_requested:
                break

            folders = create_day_folders(day)

            csv_path = os.path.join(
                folders["csv"],
                f"{day}.csv"
            )

            csv_file = open(
                csv_path,
                "w",
                newline="",
                encoding="utf-8"
            )

            csv_writer = csv.writer(csv_file)

            csv_writer.writerow([
                "date",
                "offset",
                "vd",
                "primary_status",
                "secondary_status",
                "matched"
            ])

            # =========================================
            # LOOP IDS
            # =========================================

            for request_id in range(
                START_ID,
                END_ID + 1,
                STEP
            ):

                if stop_requested:
                    break

                # =====================================
                # PRIMARY API
                # =====================================

                primary_result = fetch_primary(
                    primary_api,
                    headers,
                    day,
                    request_id
                )

                log_primary(
                    json.dumps(
                        primary_result,
                        indent=2,
                        ensure_ascii=False
                    )
                )

                # =====================================
                # BUILD BODY
                # =====================================

                secondary_body = (
                    build_secondary_body(
                        primary_result,
                        request_id,
                        day
                    )
                )

                # =====================================
                # SECONDARY API
                # =====================================

                secondary_result = (
                    call_secondary_api(
                        secondary_api,
                        headers,
                        secondary_body
                    )
                )

                log_secondary(
                    json.dumps(
                        secondary_result,
                        indent=2,
                        ensure_ascii=False
                    )
                )

                # =====================================
                # SAVE PRIMARY
                # =====================================

                with open(
                    os.path.join(
                        folders["primary"],
                        f"{request_id}.json"
                    ),
                    "w",
                    encoding="utf-8"
                ) as f:

                    json.dump(
                        primary_result,
                        f,
                        indent=2,
                        ensure_ascii=False
                    )

                # =====================================
                # SAVE SECONDARY
                # =====================================

                with open(
                    os.path.join(
                        folders["secondary"],
                        f"{request_id}.json"
                    ),
                    "w",
                    encoding="utf-8"
                ) as f:

                    json.dump(
                        secondary_result,
                        f,
                        indent=2,
                        ensure_ascii=False
                    )

                # =====================================
                # VALIDATION
                # =====================================

                matched = (
                    primary_result["data"]
                    ==
                    secondary_result["data"]
                )

                validation_data = {
                    "date": day,
                    "offset": request_id,
                    "matched": matched,
                    "primary_status":
                        primary_result["status"],
                    "secondary_status":
                        secondary_result["status"],
                    "vd":
                        primary_result["vd"]
                }

                with open(
                    os.path.join(
                        folders["validation"],
                        f"{request_id}.json"
                    ),
                    "w",
                    encoding="utf-8"
                ) as f:

                    json.dump(
                        validation_data,
                        f,
                        indent=2,
                        ensure_ascii=False
                    )

                # =====================================
                # CSV
                # =====================================

                csv_writer.writerow([
                    day,
                    request_id,
                    primary_result["vd"],
                    primary_result["status"],
                    secondary_result["status"],
                    matched
                ])

                csv_file.flush()

                # =====================================
                # DELAY
                # =====================================

                if (
                    primary_result["status"] == 200
                    and
                    secondary_result["status"] == 200
                ):
                    delay = SUCCESS_DELAY
                else:
                    delay = ERROR_DELAY

                for _ in range(delay):

                    if stop_requested:
                        break

                    time.sleep(1)

            csv_file.close()

    finally:

        running = False

        log_primary("PROCESS COMPLETED")

        log_secondary("PROCESS COMPLETED")


# =========================================================
# THREAD
# =========================================================

def start_process():

    threading.Thread(
        target=process,
        daemon=True
    ).start()


start_btn.config(command=start_process)

stop_btn.config(command=stop_fetch)

# =========================================================
# RUN
# =========================================================

root.mainloop()