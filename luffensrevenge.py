#!/usr/bin/env python3

import requests
import sys
import os
import re
import getpass
import time
import random
from datetime import datetime
from bs4 import BeautifulSoup
import json
import socket

# COLORS
RESET = "\033[0m"
BOLD = "\033[1m"
WHITE = "\033[97m"
RUBY = "\033[38;5;52m"
RUBY_FAINT = "\033[38;5;131m"
UNDERLINE = "\033[4m"
DARK_RUBY = "\033[38;5;88m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"

SECURITY_KEY = "YOUR_SECRET_KEY_HERE"

REPORT_OPTIONS = [
    "Spam or Scam",
    "Bullying or Harassment",
    "Hate Speech or Symbols",
    "Violence or Threats",
    "Impersonation",
    "Self-Injury or Suicide",
    "Nudity or Sexual Activity",
    "Copyright Violation",
    "Underage Account",
    "False Information",
    "Business Impersonation",
    "Trademark Violation",
    "Consumer Policy Violation",
    "Counterfeit Goods"
]

MAIN_OPTIONS = [
    "Automated Instagram Reporting",
    "Instagram Password Reset Tool",
    "Instagram Username Autoclaimer",
    "Instagram Username Availability Checker",
    "Instagram Username Swap Tracker",
    "Instagram Username Snipe Bot",
    "Exit"
]

def print_ruby_banner():
    box_w = 50
    lines = [
        "Exe Instagram Report Bot".center(box_w),
        "",
        "Secure, Enhanced, and Reliable".center(box_w),
        "",
        "Luffens Revenge".center(box_w)
    ]
    print(RUBY + BOLD + "┌" + "─"*box_w + "┐" + RESET)
    for l in lines:
        print(RUBY + BOLD + "│" + RESET + WHITE + l + RUBY + BOLD + "│" + RESET)
    print(RUBY + BOLD + "└" + "─"*box_w + "┘" + RESET)
    print()  # Space after banner

def print_main_menu():
    row_w = 7
    col_w = 42
    print(DARK_RUBY + BOLD + "┌" + "─"*row_w + "┬" + "─"*col_w + "┐" + RESET)
    print(DARK_RUBY + BOLD + "│" + RESET + WHITE + BOLD + " No.   " + DARK_RUBY + BOLD + "│" + RESET + WHITE + BOLD + " Option".ljust(col_w) + DARK_RUBY + BOLD + "│" + RESET)
    print(DARK_RUBY + BOLD + "├" + "─"*row_w + "┼" + "─"*col_w + "┤" + RESET)
    for idx, opt in enumerate(MAIN_OPTIONS, 1):
        num = f"{idx}".ljust(row_w)
        print(
            DARK_RUBY + BOLD + "│" + RESET +
            RUBY_FAINT + BOLD + num + RESET +
            DARK_RUBY + BOLD + "│" + RESET +
            RUBY_FAINT + opt.ljust(col_w) + RESET +
            DARK_RUBY + BOLD + "│" + RESET
        )
        if idx < len(MAIN_OPTIONS):
            print(DARK_RUBY + BOLD + "├" + "─"*row_w + "┼" + "─"*col_w + "┤" + RESET)
    print(DARK_RUBY + BOLD + "└" + "─"*row_w + "┴" + "─"*col_w + "┘" + RESET)

def print_report_table():
    row_w = 7
    col_w = 32
    print(RUBY + BOLD + "┌" + "─"*row_w + "┬" + "─"*col_w + "┐" + RESET)
    print(RUBY + BOLD + "│" + RESET + WHITE + BOLD + " No.   " + RUBY + BOLD + "│" + RESET + WHITE + BOLD + " Reason".ljust(col_w) + RUBY + BOLD + "│" + RESET)
    print(RUBY + BOLD + "├" + "─"*row_w + "┼" + "─"*col_w + "┤" + RESET)
    for idx, reason in enumerate(REPORT_OPTIONS, 1):
        num = f"{idx}".ljust(row_w)
        print(
            RUBY + BOLD + "│" + RESET +
            RUBY_FAINT + BOLD + num + RESET +
            RUBY + BOLD + "│" + RESET +
            RUBY_FAINT + reason.ljust(col_w) + RESET +
            RUBY + BOLD + "│" + RESET
        )
        if idx < len(REPORT_OPTIONS):
            print(RUBY + BOLD + "├" + "─"*row_w + "┼" + "─"*col_w + "┤" + RESET)
    print(RUBY + BOLD + "└" + "─"*row_w + "┴" + "─"*col_w + "┘" + RESET)

# --- Automated Instagram Reporting ---

def authenticate(username, password):
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Referer": "https://www.instagram.com/accounts/login/",
        "X-IG-App-ID": "936619743392459"
    })
    resp = session.get("https://www.instagram.com/accounts/login/")
    csrf_token = resp.cookies.get_dict().get('csrftoken')
    session.headers.update({
        "X-CSRFToken": csrf_token,
        "Content-Type": "application/x-www-form-urlencoded"
    })
    login_data = {
        "username": username,
        "enc_password": f"#PWD_INSTAGRAM_BROWSER:0:{int(time.time())}:{password}",
        "queryParams": "{}",
        "optIntoOneTap": "false"
    }
    login_resp = session.post(
        "https://www.instagram.com/accounts/login/ajax/",
        data=login_data,
        allow_redirects=True,
        timeout=15
    )
    result = login_resp.json()
    if result.get("authenticated"):
        print(GREEN + BOLD + "[+] Login successful." + RESET)
        return session
    else:
        print(RED + BOLD + f"[!] Login failed: {result.get('message', 'Please check your credentials.')}" + RESET)
        sys.exit(1)

def get_target_id(target, session):
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Referer": f"https://www.instagram.com/{target}/",
    })
    url = f'https://www.instagram.com/api/v1/users/web_profile_info/?username={target}'
    resp = session.get(url, timeout=15)
    if resp.status_code != 200:
        print(WHITE + f"[!] Failed to fetch user info (status {resp.status_code})" + RESET)
        sys.exit(1)
    json_data = resp.json()
    try:
        return json_data['data']['user']['id']
    except Exception:
        pass
    try:
        return json_data['user']['id']
    except Exception:
        pass
    m = re.search(r'"profile_id":"(\d+)"', resp.text)
    if m:
        return m.group(1)
    print(WHITE + "[!] Unable to extract target user ID from response." + RESET)
    sys.exit(1)

def report_user(target_id, sessionid, csrftoken, report_type, target_username, report_number):
    url = f"https://i.instagram.com/users/{target_id}/flag/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/110.0",
        "Host": "i.instagram.com",
        "cookie": f"sessionid={sessionid}",
        "X-CSRFToken": csrftoken,
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"
    }
    data = f'source_name=&reason_id={report_type}&frx_context='
    try:
        resp = requests.post(url, headers=headers, data=data, allow_redirects=False, timeout=15)
        if resp.status_code == 429:
            print(f"[{report_number}] Ban with status code [{resp.status_code}] for @{target_username}.")
        elif resp.status_code == 500:
            print(f"[{report_number}] Target Not Found with status code [{resp.status_code}] for @{target_username}.")
        else:
            print(f"[{report_number}] Report Done with status code [{resp.status_code}] for @{target_username}.")
    except Exception as e:
        print(f"[{report_number}] Report Failed for @{target_username}: {e}")

def get_reason_id(choice):
    return {
        1: "spam",
        2: "harassment",
        3: "hate",
        4: "violence",
        5: "impersonation",
        6: "selfinjury",
        7: "nudity",
        8: "copyright",
        9: "underage",
        10: "falseinfo",
        11: "businessimpersonation",
        12: "trademark",
        13: "consumerpolicy",
        14: "counterfeit"
    }.get(choice, "spam")

def automated_reporting():
    print(BOLD + WHITE + "\n[+] Enter your Instagram credentials and the target." + RESET)
    username = input(BOLD + WHITE + "Instagram Username: " + RESET).strip()
    password = getpass.getpass(BOLD + WHITE + "Instagram Password: " + RESET).strip()
    if not username or not password:
        print(WHITE + "[!] Username and password are required." + RESET)
        return
    target = input(BOLD + WHITE + "Username to report: " + RESET).strip()
    if not target:
        print(WHITE + "[!] Target username is required." + RESET)
        return
    print(BOLD + WHITE + UNDERLINE + "Reporting Options" + RESET)
    print_report_table()
    print()
    while True:
        try:
            choice = int(input(BOLD + WHITE + "Enter the number of your choice: " + RESET))
            if not (1 <= choice <= len(REPORT_OPTIONS)):
                print(WHITE + BOLD + "[!] Invalid choice." + RESET)
            else:
                break
        except ValueError:
            print(WHITE + BOLD + "[!] Please enter a valid number." + RESET)
    reason_id = get_reason_id(choice)
    while True:
        try:
            times = int(input(BOLD + WHITE + "How many times to report (1-500): " + RESET))
            if not (1 <= times <= 500):
                print(WHITE + BOLD + "[!] Please enter a number between 1 and 500." + RESET)
            else:
                break
        except ValueError:
            print(WHITE + BOLD + "[!] Please enter a valid number." + RESET)
    session = authenticate(username, password)
    sessionid = session.cookies.get('sessionid', '')
    csrftoken = session.cookies.get('csrftoken', '')
    target_id = get_target_id(target, session)
    print(f"\nReporting username: @{target} {times} times for reason: {REPORT_OPTIONS[choice-1]}\n")
    for i in range(1, times+1):
        report_user(target_id, sessionid, csrftoken, choice, target, i)
        time.sleep(0.3)
    print(f"\nCompleted {times} automated reports for @{target}.\n")

# --- Instagram Password Reset Tool ---

def is_email(query):
    return bool(re.match(r'^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$', query))

def instagram_profile_exists(username):
    url = f'https://www.instagram.com/{username}/'
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        return resp.status_code == 200
    except Exception:
        return False

def email_mailbox_exists(email):
    domains = [
        'gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'aol.com', 'protonmail.com', 'zoho.com',
        'yandex.com', 'yandex.ru', 'mail.ru', 'icloud.com', 'gmx.com', 'tutanota.com'
    ]
    email = email.replace('*','a')
    try:
        user, domain = email.split('@', 1)
        domain = domain.lower()
    except Exception:
        return False

    if domain in domains:
        try:
            import dns.resolver
            answers = dns.resolver.resolve(domain, 'MX')
            if not answers:
                return False
            return None # Can't check actual mailbox, only that domain accepts mail
        except Exception:
            return False
    else:
        try:
            import dns.resolver
            answers = dns.resolver.resolve(domain, 'MX')
            if not answers:
                return False
            return None
        except Exception:
            return False

def print_reset_attempt_display(attempt_num, user, is_email, username_exists, status, reset_sent_to=None, email_status="Uncreated/Available", email_hint=None):
    EDGE = "\033[38;5;88m"
    TEXT = "\033[97m"
    RESET = "\033[0m"
    BOLD = "\033[1m"
    def col(label, value):
        return f"{TEXT}{label:<20}{RESET}: {value}"

    if email_hint:
        email_status_display = f"{email_status} ({email_hint})"
    else:
        email_status_display = email_status

    print(f"\n{EDGE}|{RESET}\n"
          f"{col('Username status', 'Taken' if username_exists else 'Available')}\n"
          f"{EDGE}|{RESET}\n"
          f"{col('Email status', email_status_display)}\n"
          f"{EDGE}|{RESET}\n"
          f"{col('External validity', 'Unknown')}\n"
          f"{EDGE}|{RESET}\n")
    print(EDGE + "|" + RESET + "\n" + EDGE + "|" + RESET + ("─" * 65) + EDGE + "|" + RESET)
    print(f"\n{EDGE}|{RESET}\n"
          f"{col('Attempt', attempt_num)}\n"
          f"{EDGE}|{RESET}\n"
          f"{col('Username/Email', user)}\n"
          f"{EDGE}|{RESET}\n"
          f"{col('Is Email', str(is_email))}\n"
          f"{EDGE}|{RESET}\n"
          f"{col('Username Exists', str(username_exists))}\n"
          f"{EDGE}|{RESET}\n"
          f"{col('Status', status)}\n"
          + (f"{EDGE}|{RESET}\n{col('Reset sent to', reset_sent_to)}\n" if reset_sent_to else "")
          + f"{EDGE}|{RESET}\n")

def password_reset_tool():
    print(RUBY + BOLD + "\n[+] Instagram Password Reset Tool\n" + RESET)
    users = []
    user_input = input(BOLD + WHITE + "Enter username(s) or email(s) (comma-separated): " + RESET).strip()
    if ',' in user_input:
        users = [u.strip().lstrip("@") for u in user_input.split(",") if u.strip()]
    elif user_input:
        users.append(user_input.strip().lstrip("@"))
    else:
        print(WHITE + "[!] No usernames or emails entered." + RESET)
        return

    for idx, user in enumerate(users, 1):
        is_email_flag = bool(is_email(user))
        username_exists = instagram_profile_exists(user) if not is_email_flag else False

        headers = {
            'authority': 'www.instagram.com',
            'accept': '*/*',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.instagram.com',
            'referer': 'https://www.instagram.com/accounts/password/reset/',
            'user-agent': 'Mozilla/5.0 (Linux; Android 10)',
            'x-asbd-id': '129477',
            'x-csrftoken': 'missing',
            'x-ig-app-id': '936619743392459',
            'x-requested-with': 'XMLHttpRequest',
        }
        data = {'email_or_username': user, 'jazoest': '22210'}
        status = "Unknown"
        reset_sent_to = None
        email_status = "Unknown"
        email_hint = None

        try:
            res = requests.post(
                "https://www.instagram.com/api/v1/web/accounts/account_recovery_send_ajax/",
                headers=headers,
                data=data,
                timeout=7
            ).text

            if "No users found" in res:
                status = "Failed (No users found)"
                email_status = "Uncreated/Available"
                email_hint = None
            elif '"status":"ok"' in res:
                status = "Success"
                m = re.search(r'[\w\*]+@[\w\*]+\.\w+', res)
                if username_exists:
                    if m:
                        reset_sent_to = m.group(0)
                        email_hint = reset_sent_to
                        mailbox_check = email_mailbox_exists(reset_sent_to)
                        if mailbox_check is True:
                            email_status = "Taken"
                        elif mailbox_check is False:
                            email_status = "Uncreated/Available"
                        else:
                            email_status = "Unknown"
                    else:
                        email_status = "Unknown"
                        email_hint = None
                else:
                    email_status = "Uncreated/Available"
                    email_hint = None
            elif any(block in res for block in ["Please wait", "Try again later", "temporarily blocked", "few minutes later"]):
                status = "Rate Limited"
                email_status = "Unknown"
                email_hint = None
            else:
                status = "Unknown"
                email_status = "Unknown"
                email_hint = None
        except Exception as e:
            status = f"Exception: {e}"
            email_status = "Unknown"
            email_hint = None

        print_reset_attempt_display(
            attempt_num=idx,
            user=user,
            is_email=is_email_flag,
            username_exists=username_exists,
            status=status,
            reset_sent_to=reset_sent_to,
            email_status=email_status,
            email_hint=email_hint
        )

# --- Instagram Username Autoclaimer ---
# ... (rest of your script remains unchanged, functions for autoclaimer, checker, tracker, snipe bot, and main loop)

def autoclaimer():
    print(DARK_RUBY + BOLD + "\n[+] Instagram Username Autoclaimer\n" + RESET)
    username = input(BOLD + WHITE + "Your Instagram Username: " + RESET).strip()
    password = getpass.getpass(BOLD + WHITE + "Your Instagram Password: " + RESET).strip()
    if not username or not password:
        print(WHITE + "[!] Username and password are required." + RESET)
        return
    targets = input(BOLD + WHITE + "Username(s) to try (comma separated): " + RESET).strip()
    target_list = [t.strip() for t in targets.split(",") if t.strip()]
    if not target_list:
        print(WHITE + "[!] Provide at least one target username." + RESET)
        return
    session = authenticate(username, password)
    sessionid = session.cookies.get('sessionid', '')
    csrftoken = session.cookies.get('csrftoken', '')
    for target in target_list:
        print(DARK_RUBY + BOLD + f"\nTrying to claim username: {target}" + RESET)
        available = is_username_available(target)
        if available:
            print(GREEN + f"Username '{target}' is available, attempting to claim..." + RESET)
            claimed = attempt_claim(session, target)
            if claimed:
                print(GREEN + f"Successfully claimed: {target}" + RESET)
            else:
                print(RED + f"Failed to claim: {target}" + RESET)
        else:
            print(RED + f"Username '{target}' is not available." + RESET)
        time.sleep(random.uniform(1.2, 2.5))

def attempt_claim(session, target_username):
    csrftoken = session.cookies.get('csrftoken', '')
    sessionid = session.cookies.get('sessionid', '')
    profile_data = {
        "first_name": "ExeClaim",
        "email": "test@example.com",
        "username": target_username,
        "phone_number": "",
        "biography": "",
        "external_url": "",
        "chaining_enabled": "on"
    }
    headers = {
        "User-Agent": "Mozilla/5.0",
        "X-CSRFToken": csrftoken,
        "Cookie": f"sessionid={sessionid}; csrftoken={csrftoken}",
        "Referer": "https://www.instagram.com/accounts/edit/",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    resp = session.post(
        "https://www.instagram.com/accounts/edit/",
        data=profile_data,
        headers=headers,
        timeout=10
    )
    return resp.status_code == 200 and f'"username":"{target_username}"' in resp.text

def is_username_available(username):
    url = f"https://www.instagram.com/{username}/"
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    try:
        response = requests.get(url, headers=headers, timeout=5)
        return response.status_code == 404
    except:
        return False

# --- Instagram Username Availability Checker ---

def username_availability_checker():
    print(DARK_RUBY + BOLD + "\n[+] Instagram Username Availability Checker\n" + RESET)
    while True:
        username = input(BOLD + WHITE + "Username to check ('exit' to quit): " + RESET).strip()
        if username.lower() == "exit":
            break
        if not username or not re.match(r'^[a-zA-Z0-9._]{1,30}$', username):
            print(RED + "[!] Invalid username format." + RESET)
            continue
        available = is_username_available(username)
        if available:
            print(GREEN + f"✅ '{username}' is AVAILABLE!" + RESET)
        else:
            print(RED + f"❌ '{username}' is TAKEN." + RESET)

# --- Instagram Username Swap Tracker ---

def fetch_user_id(username):
    url = f'https://www.instagram.com/api/v1/users/web_profile_info/?username={username}'
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 404:
            return None, None  # Username is available
        if resp.status_code == 200:
            data = resp.json()
            try:
                user = data['data']['user']
            except KeyError:
                user = data.get('user', {})
            user_id = user.get('id')
            full_name = user.get('full_name', '')
            return user_id, full_name
        return "error", None
    except Exception as e:
        return "error", None

def username_swap_tracker():
    print(DARK_RUBY + BOLD + "\n[+] Instagram Username Swap Tracker\n" + RESET)
    username = input(BOLD + WHITE + "Enter Instagram username to track: " + RESET).strip()
    poll_interval = input(BOLD + WHITE + "Seconds between checks (default 2): " + RESET).strip()
    try:
        poll_interval = int(poll_interval)
    except:
        poll_interval = 2
    print(DARK_RUBY + f"Tracking username: '{username}' every {poll_interval} seconds." + RESET)
    last_user_id = None
    while True:
        user_id, full_name = fetch_user_id(username)
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if user_id is None:
            print(f"[{now}] Username '{username}' is AVAILABLE!")
            last_user_id = None
        elif user_id == "error":
            print(f"[{now}] Error fetching username info. Retrying...")
        else:
            if last_user_id is None:
                print(f"[{now}] Username '{username}' is now claimed by user ID: {user_id} ({full_name})")
                last_user_id = user_id
            elif user_id != last_user_id:
                print(f"[{now}] SWAP DETECTED! Username '{username}' moved to new user ID: {user_id} ({full_name})")
                last_user_id = user_id
        time.sleep(poll_interval)

# --- Instagram Username Snipe Bot ---

def print_snipe_banner():
    box_w = 50
    lines = [
        "Instagram Username Snipe Bot".center(box_w),
        "",
        "Fastest Way to Claim Usernames".center(box_w),
        "",
        "by Klaws".center(box_w)
    ]
    print(DARK_RUBY + BOLD + "┌" + "─"*box_w + "┐" + RESET)
    for l in lines:
        print(DARK_RUBY + BOLD + "│" + RESET + WHITE + l + DARK_RUBY + BOLD + "│" + RESET)
    print(DARK_RUBY + BOLD + "└" + "─"*box_w + "┘" + RESET)
    print()  # Space after banner

def snipe_authenticate(username, password):
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Referer": "https://www.instagram.com/accounts/login/",
        "X-IG-App-ID": "936619743392459"
    })
    try:
        resp = session.get("https://www.instagram.com/accounts/login/")
        csrf_token = resp.cookies.get_dict().get('csrftoken')
        session.headers.update({
            "X-CSRFToken": csrf_token,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        login_data = {
            "username": username,
            "enc_password": f"#PWD_INSTAGRAM_BROWSER:0:{int(time.time())}:{password}",
            "queryParams": "{}",
            "optIntoOneTap": "false"
        }
        login_resp = session.post(
            "https://www.instagram.com/accounts/login/ajax/",
            data=login_data,
            allow_redirects=True,
            timeout=15
        )
        result = login_resp.json()
        if result.get("authenticated"):
            print(GREEN + BOLD + "[+] Login successful." + RESET)
            return session
        else:
            print(RED + BOLD + f"[!] Login failed: {result.get('message', 'Please check your credentials.')}" + RESET)
            sys.exit(1)
    except Exception as e:
        print(RED + BOLD + f"[!] Exception during login: {e}" + RESET)
        sys.exit(1)

def snipe_is_username_available(username):
    url = f"https://www.instagram.com/{username}/"
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    try:
        response = requests.get(url, headers=headers, timeout=5)
        return response.status_code == 404
    except Exception:
        return False

def snipe_get_profile_email(session):
    edit_url = "https://www.instagram.com/accounts/edit/"
    resp = session.get(edit_url)
    try:
        email = resp.json().get('email')
    except Exception:
        m = re.search(r'"email":"(.*?)"', resp.text)
        email = m.group(1) if m else "test@example.com"
    return email

def snipe_attempt_claim(session, target_username):
    csrftoken = session.cookies.get('csrftoken', '')
    sessionid = session.cookies.get('sessionid', '')
    email = snipe_get_profile_email(session)
    profile_data = {
        "first_name": "InstaSnipe",
        "email": email,
        "username": target_username,
        "phone_number": "",
        "biography": "",
        "external_url": "",
        "chaining_enabled": "on"
    }
    headers = {
        "User-Agent": "Mozilla/5.0",
        "X-CSRFToken": csrftoken,
        "Cookie": f"sessionid={sessionid}; csrftoken={csrftoken}",
        "Referer": "https://www.instagram.com/accounts/edit/",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    try:
        resp = session.post(
            "https://www.instagram.com/accounts/edit/",
            data=profile_data,
            headers=headers,
            timeout=10
        )
        if resp.status_code == 200 and f'"username":"{target_username}"' in resp.text:
            return True
        return False
    except Exception as e:
        print(RED + f"[!] Exception during claim: {e}" + RESET)
        return False

def snipe_bot():
    print_snipe_banner()
    print(BOLD + WHITE + "Enter your Instagram account to attempt sniping:" + RESET)
    ig_user = input(BOLD + WHITE + "Your Instagram Username: " + RESET).strip()
    ig_pass = getpass.getpass(BOLD + WHITE + "Your Instagram Password: " + RESET).strip()
    target_username = input(BOLD + WHITE + "Username to Snipe: " + RESET).strip()
    interval = input(BOLD + WHITE + "Check interval in seconds (default 1): " + RESET).strip()
    try:
        interval = float(interval)
        if interval < 0.5:
            interval = 0.5
    except:
        interval = 1.0

    print(BOLD + WHITE + "\n[+] Logging in..." + RESET)
    session = snipe_authenticate(ig_user, ig_pass)
    print(BOLD + WHITE + f"[+] Monitoring @{target_username} for availability. Press Ctrl+C to stop." + RESET)
    attempt_count = 0
    try:
        while True:
            attempt_count += 1
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if snipe_is_username_available(target_username):
                print(GREEN + f"\n[{now}] Username '{target_username}' is AVAILABLE! Attempting to claim..." + RESET)
                success = snipe_attempt_claim(session, target_username)
                if success:
                    print(GREEN + BOLD + f"[SUCCESS] Username '{target_username}' has been sniped and claimed!" + RESET)
                    break
                else:
                    print(RED + f"[{now}] Claim attempt failed! Retrying..." + RESET)
            else:
                print(f"[{now}] Attempt {attempt_count}: Username still taken.", end="\r")
            time.sleep(interval)
    except KeyboardInterrupt:
        print(RED + "\n[!] Stopped by user." + RESET)

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print_ruby_banner()
    while True:
        print(BOLD + WHITE + UNDERLINE + "Main Menu" + RESET)
        print_main_menu()
        print()
        try:
            menu_choice = int(input(BOLD + WHITE + "Enter the number of your choice: " + RESET))
        except ValueError:
            print(WHITE + BOLD + "[!] Please enter a valid number." + RESET)
            continue

        if menu_choice == 1:
            automated_reporting()
        elif menu_choice == 2:
            password_reset_tool()
        elif menu_choice == 3:
            autoclaimer()
        elif menu_choice == 4:
            username_availability_checker()
        elif menu_choice == 5:
            username_swap_tracker()
        elif menu_choice == 6:
            snipe_bot()
        elif menu_choice == 7:
            print("Goodbye!")
            break
        else:
            print("[!] Invalid menu option.")

if __name__ == "__main__":
    main()

# ========== BEGIN: Async Instagram Snipe Code (COPYPASTE) ==========

import asyncio
import httpx

def get_instagram_session_cookies_async(username, password):
    import requests, time
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Referer": "https://www.instagram.com/accounts/login/",
        "X-IG-App-ID": "936619743392459"
    })
    resp = session.get("https://www.instagram.com/accounts/login/")
    csrf_token = resp.cookies.get_dict().get('csrftoken')
    session.headers.update({
        "X-CSRFToken": csrf_token,
        "Content-Type": "application/x-www-form-urlencoded"
    })
    login_data = {
        "username": username,
        "enc_password": f"#PWD_INSTAGRAM_BROWSER:0:{int(time.time())}:{password}",
        "queryParams": "{}",
        "optIntoOneTap": "false"
    }
    login_resp = session.post(
        "https://www.instagram.com/accounts/login/ajax/",
        data=login_data,
        allow_redirects=True,
        timeout=15
    )
    result = login_resp.json()
    if not result.get("authenticated"):
        print("[!] Session login failed:", result.get('message', 'Please check your credentials.'))
        return None, None, None
    cookies = session.cookies.get_dict()
    csrf = cookies.get("csrftoken")
    sessionid = cookies.get("sessionid")
    return cookies, csrf, sessionid

async def is_available_async(client, username):
    url = f"https://www.instagram.com/{username}/"
    try:
        resp = await client.get(url, timeout=5)
        return resp.status_code == 404
    except Exception as e:
        print(f"[!] Error checking availability: {e}")
        return False

async def claim_username_async(client, target_username, email, csrf, sessionid):
    url = "https://www.instagram.com/accounts/edit/"
    data = {
        "first_name": "FASTCLAIM",
        "email": email,
        "username": target_username,
        "phone_number": "",
        "biography": "",
        "external_url": "",
        "chaining_enabled": "on"
    }
    headers = {
        "User-Agent": "Mozilla/5.0",
        "X-CSRFToken": csrf,
        "Cookie": f"sessionid={sessionid}; csrftoken={csrf}",
        "Referer": "https://www.instagram.com/accounts/edit/",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    try:
        resp = await client.post(url, data=data, headers=headers)
        return resp.status_code == 200 and f'"username":"{target_username}"' in resp.text
    except Exception as e:
        print(f"[!] Error claiming username: {e}")
        return False

async def enhanced_snipe_main(target_username, ig_username, ig_password, email):
    cookies, csrf, sessionid = get_instagram_session_cookies_async(ig_username, ig_password)
    if not cookies or not csrf or not sessionid:
        print("[!] Could not get IG session, aborting.")
        return
    async with httpx.AsyncClient(headers={
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.instagram.com/accounts/edit/"
    }, cookies=cookies) as client:
        print(f"[*] ENHANCED SNIPER RUNNING! Target: {target_username} | Account: {ig_username}")
        attempt = 0
        while True:
            attempt += 1
            if await is_available_async(client, target_username):
                print(f"[*] {target_username} is AVAILABLE! Attempting claim...")
                success = await claim_username_async(client, target_username, email, csrf, sessionid)
                if success:
                    print(f"[SUCCESS] Username '{target_username}' has been sniped and claimed!")
                    break
                else:
                    print("[!] Claim failed! Retrying...")
            else:
                print(f"Attempt {attempt}: Still taken...", end="\r")
            await asyncio.sleep(0.2)

def run_enhanced_async_snipe_bot():
    print("\n[+] Enhanced Async Instagram Snipe Bot (Manual Launch at end of script)")
    ig_user = input("Your Instagram Username: ").strip()
    ig_pass = getpass.getpass("Your Instagram Password: ").strip()
    target_username = input("Username to Snipe: ").strip()
    email = input("Email attached to account: ").strip()
    print("[*] Starting enhanced snipe bot...")
    asyncio.run(enhanced_snipe_main(target_username, ig_user, ig_pass, email))

# ========== END: Async Instagram Snipe Code (COPYPASTE) ==========