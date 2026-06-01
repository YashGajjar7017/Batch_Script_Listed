import requests
import json
import csv
import time
import threading
import os
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

# =========================================================
# CONFIG
# =========================================================

PRIMARY_API = (
    "http://192.168.4.1/api/history?"
    "day={day}&vd={vd}&offset={id}&limit=96"
)

# DIFFERENT VALIDATION API
SECONDARY_API = (
    "http://192.168.4.1/api/validate"
)

# VD AUTO RETRY ARRAY
VD_ARRAY = [5, 6, 7, 8, 9, 10]

START_ID = 0
END_ID = 200
STEP = 5

SUCCESS_DELAY = 3
ERROR_DELAY = 10

# DEFAULT LAST 15 DAYS
DEFAULT_LAST_DAYS = 15

SECONDARY_METHOD = "POST"

# =========================================================
# GLOBALS
# =========================================================

running = False
stop_requested = False

# =========================================================
# ROOT OUTPUT FOLDER
# =========================================================

ROOT_FOLDER = "API_FETCH_OUTPUT"

os.makedirs(ROOT_FOLDER, exist_ok=True)

# =========================================================
# GUI
# =========================================================

root = tk.Tk()

root.title("Advanced Dual API Validator")

root.geometry("1900x1050")

main_frame = ttk.Frame(
    root,
    padding=10
)

main_frame.pack(
    fill="both",
    expand=True
)

# =========================================================
# TOP SECTION
# =========================================================

top_frame = ttk.Frame(main_frame)

top_frame.pack(fill="x", pady=5)

# =========================================================
# TOKEN
# =========================================================

ttk.Label(
    top_frame,
    text="Bearer Token"
).grid(
    row=0,
    column=0,
    padx=5
)

token_entry = ttk.Entry(
    top_frame,
    width=90,
    show="*"
)

token_entry.grid(
    row=0,
    column=1,
    padx=5
)

# =========================================================
# PRIMARY API
# =========================================================

ttk.Label(
    top_frame,
    text="Primary API"
).grid(
    row=1,
    column=0,
    padx=5
)

primary_api_entry = ttk.Entry(
    top_frame,
    width=140
)

primary_api_entry.grid(
    row=1,
    column=1,
    padx=5
)

primary_api_entry.insert(
    0,
    PRIMARY_API
)

# =========================================================
# SECONDARY API
# =========================================================

ttk.Label(
    top_frame,
    text="Secondary API"
).grid(
    row=2,
    column=0,
    padx=5
)

secondary_api_entry = ttk.Entry(
    top_frame,
    width=140
)

secondary_api_entry.grid(
    row=2,
    column=1,
    padx=5
)

secondary_api_entry.insert(
    0,
    SECONDARY_API
)

# =========================================================
# FROM DATE
# =========================================================

ttk.Label(
    top_frame,
    text="From Date"
).grid(
    row=3,
    column=0,
    padx=5
)

from_date_entry = ttk.Entry(
    top_frame,
    width=25
)

from_date_entry.grid(
    row=3,
    column=1,
    sticky="w",
    padx=5
)

# AUTO LAST 15 DAYS
from_date_entry.insert(
    0,
    (
        datetime.now()
        - timedelta(days=DEFAULT_LAST_DAYS)
    ).strftime("%Y-%m-%d")
)

# =========================================================
# TO DATE
# =========================================================

ttk.Label(
    top_frame,
    text="To Date"
).grid(
    row=4,
    column=0,
    padx=5
)

to_date_entry = ttk.Entry(
    top_frame,
    width=25
)

to_date_entry.grid(
    row=4,
    column=1,
    sticky="w",
    padx=5
)

to_date_entry.insert(
    0,
    datetime.now().strftime("%Y-%m-%d")
)

# =========================================================
# SECONDARY METHOD
# =========================================================

ttk.Label(
    top_frame,
    text="Secondary Method"
).grid(
    row=5,
    column=0,
    padx=5
)

method_var = tk.StringVar()

method_var.set("POST")

method_dropdown = ttk.Combobox(
    top_frame,
    textvariable=method_var,
    values=["GET", "POST"],
    width=20
)

method_dropdown.grid(
    row=5,
    column=1,
    sticky="w",
    padx=5
)

# =========================================================
# BUTTONS
# =========================================================

button_frame = ttk.Frame(main_frame)

button_frame.pack(
    fill="x",
    pady=10
)

fetch_btn = ttk.Button(
    button_frame,
    text="START FETCH"
)

fetch_btn.pack(
    side="left",
    padx=5
)

stop_btn = ttk.Button(
    button_frame,
    text="STOP"
)

stop_btn.pack(
    side="left",
    padx=5
)

# =========================================================
# STATUS
# =========================================================

status_var = tk.StringVar()

status_var.set("Idle")

status_label = ttk.Label(
    main_frame,
    textvariable=status_var,
    font=("Arial", 11, "bold")
)

status_label.pack(
    anchor="w",
    pady=5
)

# =========================================================
# SIDE BY SIDE RESPONSE VIEW
# =========================================================

response_frame = ttk.Frame(main_frame)

response_frame.pack(
    fill="both",
    expand=True
)

# =========================================================
# PRIMARY RESPONSE BOX
# =========================================================

primary_frame = ttk.LabelFrame(
    response_frame,
    text="PRIMARY API RESPONSE"
)

primary_frame.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

primary_output = scrolledtext.ScrolledText(
    primary_frame,
    wrap=tk.WORD,
    font=("Consolas", 10)
)

primary_output.pack(
    fill="both",
    expand=True
)

# =========================================================
# SECONDARY RESPONSE BOX
# =========================================================

secondary_frame = ttk.LabelFrame(
    response_frame,
    text="SECONDARY API RESPONSE"
)

secondary_frame.pack(
    side="left",
    fill="both",
    expand=True,
    padx=5
)

secondary_output = scrolledtext.ScrolledText(
    secondary_frame,
    wrap=tk.WORD,
    font=("Consolas", 10)
)

secondary_output.pack(
    fill="both",
    expand=True
)

# =========================================================
# HELPERS
# =========================================================

def log_primary(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    final_message = (
        f"[{timestamp}] {message}\n"
    )

    primary_output.insert(
        tk.END,
        final_message
    )

    primary_output.see(tk.END)

    print(final_message)


def log_secondary(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    final_message = (
        f"[{timestamp}] {message}\n"
    )

    secondary_output.insert(
        tk.END,
        final_message
    )

    secondary_output.see(tk.END)

    print(final_message)


# =========================================================
# GENERATE DATE RANGE
# =========================================================

def generate_dates(
    start_date,
    end_date
):

    start = datetime.strptime(
        start_date,
        "%Y-%m-%d"
    )

    end = datetime.strptime(
        end_date,
        "%Y-%m-%d"
    )

    dates = []

    while start <= end:

        dates.append(
            start.strftime("%Y-%m-%d")
        )

        start += timedelta(days=1)

    return dates


# =========================================================
# CREATE DAY FOLDERS
# =========================================================

def create_day_folders(day):

    base_day_folder = os.path.join(
        ROOT_FOLDER,
        day
    )

    folders = {
        "base": base_day_folder,
        "primary_json": os.path.join(
            base_day_folder,
            "PRIMARY_API_JSON"
        ),
        "secondary_json": os.path.join(
            base_day_folder,
            "SECONDARY_API_JSON"
        ),
        "validation": os.path.join(
            base_day_folder,
            "VALIDATION_REPORT"
        ),
        "csv": os.path.join(
            base_day_folder,
            "CSV"
        )
    }

    for folder in folders.values():
        os.makedirs(folder, exist_ok=True)

    return folders


# =========================================================
# STOP
# =========================================================

def stop_fetch():

    global stop_requested

    stop_requested = True

    status_var.set("Stopping...")

    log_primary("STOP REQUESTED")

    log_secondary("STOP REQUESTED")


# =========================================================
# MAIN FETCH
# =========================================================

def fetch_data():

    global running
    global stop_requested

    if running:
        return

    token = token_entry.get().strip()

    primary_api = primary_api_entry.get().strip()

    secondary_api = secondary_api_entry.get().strip()

    from_date = from_date_entry.get().strip()

    to_date = to_date_entry.get().strip()

    if not token:

        messagebox.showerror(
            "Error",
            "Bearer token required"
        )

        return

    try:

        dates = generate_dates(
            from_date,
            to_date
        )

    except:

        messagebox.showerror(
            "Error",
            "Invalid date format"
        )

        return

    headers = {
        "Authorization": f"Bearer {token}"
    }

    running = True

    stop_requested = False

    fetch_btn.config(state="disabled")

    status_var.set("Running")

    try:

        for day in dates:

            if stop_requested:
                break

            folders = create_day_folders(day)

            csv_file = os.path.join(
                folders["csv"],
                f"{day}.csv"
            )

            with open(
                csv_file,
                "w",
                newline="",
                encoding="utf-8"
            ) as csvf:

                writer = csv.writer(csvf)

                writer.writerow([
                    "date",
                    "offset",
                    "vd",
                    "primary_status",
                    "secondary_status",
                    "validation"
                ])

                # =====================================
                # OFFSET LOOP
                # =====================================

                for request_id in range(
                    START_ID,
                    END_ID + 1,
                    STEP
                ):

                    if stop_requested:
                        break

                    primary_response = None
                    primary_data = None
                    primary_status = 0
                    used_vd = None

                    # =================================
                    # VD AUTO RETRY
                    # =================================

                    for vd in VD_ARRAY:

                        try:

                            primary_url = (
                                primary_api.format(
                                    day=day,
                                    id=request_id,
                                    vd=vd
                                )
                            )

                            log_primary(
                                f"\nTRYING VD={vd}\n"
                                f"{primary_url}"
                            )

                            primary_response = (
                                requests.get(
                                    primary_url,
                                    headers=headers,
                                    timeout=15
                                )
                            )

                            primary_status = (
                                primary_response.status_code
                            )

                            try:
                                primary_data = (
                                    primary_response.json()
                                )
                            except:
                                primary_data = (
                                    primary_response.text
                                )

                            # =====================
                            # SUCCESS
                            # =====================

                            if primary_status == 200:

                                used_vd = vd

                                break

                            # =====================
                            # RETRY 4XX
                            # =====================

                            elif (
                                400
                                <= primary_status
                                <= 499
                            ):

                                log_primary(
                                    f"4XX ERROR "
                                    f"ON VD={vd}"
                                )

                                continue

                        except Exception as e:

                            primary_data = str(e)

                            log_primary(
                                primary_data
                            )

                    # =================================
                    # ALL VD FAILED
                    # =================================

                    if primary_response is None:

                        primary_status = 0

                        primary_data = {
                            "error":
                                "ALL VD FAILED"
                        }

                    # =================================
                    # SAVE PRIMARY
                    # =================================

                    primary_file = os.path.join(
                        folders["primary_json"],
                        f"primary_{request_id}.json"
                    )

                    with open(
                        primary_file,
                        "w",
                        encoding="utf-8"
                    ) as f:

                        json.dump(
                            primary_data,
                            f,
                            indent=2,
                            ensure_ascii=False
                        )

                    # =================================
                    # SECONDARY API
                    # =================================

                    try:

                        secondary_body = {
                            "date": day,
                            "offset": request_id,
                            "vd": used_vd,
                            "primary_response":
                                primary_data
                        }

                        log_secondary(
                            "\nSECONDARY BODY:\n"
                            +
                            json.dumps(
                                secondary_body,
                                indent=2,
                                ensure_ascii=False
                            )
                        )

                        # =========================
                        # POST
                        # =========================

                        if (
                            method_var.get()
                            == "POST"
                        ):

                            secondary_response = (
                                requests.post(
                                    secondary_api,
                                    headers={
                                        **headers,
                                        "Content-Type":
                                            "application/json",
                                        "Accept":
                                            "application/json"
                                    },
                                    json=secondary_body,
                                    timeout=15
                                )
                            )

                        # =========================
                        # GET
                        # =========================

                        else:

                            secondary_response = (
                                requests.get(
                                    secondary_api,
                                    headers=headers,
                                    params=secondary_body,
                                    timeout=15
                                )
                            )

                        secondary_status = (
                            secondary_response.status_code
                        )

                        try:
                            secondary_data = (
                                secondary_response.json()
                            )
                        except:
                            secondary_data = (
                                secondary_response.text
                            )

                    except Exception as e:

                        secondary_status = 0

                        secondary_data = str(e)

                    # =================================
                    # SAVE SECONDARY
                    # =================================

                    secondary_file = os.path.join(
                        folders["secondary_json"],
                        f"secondary_{request_id}.json"
                    )

                    with open(
                        secondary_file,
                        "w",
                        encoding="utf-8"
                    ) as f:

                        json.dump(
                            secondary_data,
                            f,
                            indent=2,
                            ensure_ascii=False
                        )

                    # =================================
                    # VALIDATION
                    # =================================

                    validation_result = (
                        primary_data
                        ==
                        secondary_data
                    )

                    validation_text = (
                        "MATCHED"
                        if validation_result
                        else "NOT MATCHED"
                    )

                    # =================================
                    # CSV
                    # =================================

                    writer.writerow([
                        day,
                        request_id,
                        used_vd,
                        primary_status,
                        secondary_status,
                        validation_text
                    ])

                    # =================================
                    # SIDE BY SIDE LOGGING
                    # =================================

                    log_primary(
                        "\n"
                        + "=" * 80
                        + "\nPRIMARY RESPONSE\n"
                        + "=" * 80
                        + "\n"
                        + json.dumps(
                            primary_data,
                            indent=2,
                            ensure_ascii=False
                        )
                        + "\n"
                    )

                    log_secondary(
                        "\n"
                        + "=" * 80
                        + "\nSECONDARY RESPONSE\n"
                        + "=" * 80
                        + "\n"
                        + json.dumps(
                            secondary_data,
                            indent=2,
                            ensure_ascii=False
                        )
                        + "\n"
                    )

                    # =================================
                    # STATUS LOG
                    # =================================

                    log_primary(
                        f"\nDATE : {day}\n"
                        f"OFFSET : {request_id}\n"
                        f"VD : {used_vd}\n"
                        f"STATUS : {primary_status}\n"
                    )

                    log_secondary(
                        f"\nSTATUS : "
                        f"{secondary_status}\n"
                        f"VALIDATION : "
                        f"{validation_text}\n"
                    )

                    # =================================
                    # DELAY
                    # =================================

                    if (
                        primary_status == 200
                        and secondary_status == 200
                    ):
                        delay = SUCCESS_DELAY
                    else:
                        delay = ERROR_DELAY

                    for _ in range(delay):

                        if stop_requested:
                            break

                        time.sleep(1)

        if stop_requested:

            status_var.set("Stopped")

            log_primary("TASK STOPPED")

            log_secondary("TASK STOPPED")

        else:

            status_var.set("Completed")

            log_primary(
                "ALL TASK COMPLETED"
            )

            log_secondary(
                "ALL TASK COMPLETED"
            )

    finally:

        running = False

        fetch_btn.config(state="normal")


# =========================================================
# THREAD START
# =========================================================

def start_fetch():

    threading.Thread(
        target=fetch_data,
        daemon=True
    ).start()


fetch_btn.config(command=start_fetch)

stop_btn.config(command=stop_fetch)

# =========================================================
# RUN
# =========================================================

root.mainloop()