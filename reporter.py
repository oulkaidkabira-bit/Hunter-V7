import os
import requests
import subprocess
from config import TELEGRAM_TOKEN, CHAT_ID, OLLAMA_MODEL

def generate_ai_report(vuln_type, vuln_data):
    """
    استخدام Ollama لكتابة وصف احترافي للثغرة وتأثيرها وطريقة إصلاحها.
    """
    prompt = f"""
    Write a professional bug bounty report for the following vulnerability:
    Type: {vuln_type}
    Evidence: {vuln_data}
    
    The report should include:
    1. Description: What is this vulnerability?
    2. Impact: How can an attacker exploit this?
    3. Remediation: How to fix it?
    
    Format: Markdown. Language: English.
    """
    try:
        # استدعاء Ollama عبر الـ CLI (أو API إذا كنت تفضل)
        cmd = ["ollama", "run", OLLAMA_MODEL, prompt]
        report = subprocess.check_output(cmd).decode('utf-8')
        return report
    except Exception as e:
        return f"Standard Report: {vuln_type} found at {vuln_data}. (AI generation failed: {e})"

def send_telegram_msg(message):
    """إرسال التنبيهات إلى تلغرام"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"[-] Telegram Alert Failed: {e}")

def run_reporter(domain_name):
    """
    محرك التقارير: يجمع الثغرات المؤكدة، يحللها بالذكاء الاصطناعي، ويرسل التنبيهات.
    """
    print(f"\n[📢] PHASE 6: Generating Reports & Alerts for {domain_name}...")
    
    final_reports_dir = os.path.join("output", domain_name)
    if not os.path.exists(final_reports_dir):
        print("[~] No confirmed vulnerabilities to report.")
        return

    # فحص الملفات المؤكدة في مجلد الـ Output
    confirmed_files = os.listdir(final_reports_dir)
    if not confirmed_files:
        print("[~] Output directory is empty. No bugs confirmed.")
        return

    all_findings = ""
    for file_name in confirmed_files:
        file_path = os.path.join(final_reports_dir, file_name)
        if os.path.getsize(file_path) > 0:
            with open(file_path, "r") as f:
                data = f.read()
                
            # استخراج نوع الثغرة من اسم الملف
            vuln_type = file_name.replace("_confirmed.txt", "").upper()
            
            # توليد التقرير بالذكاء الاصطناعي
            print(f"[*] AI is analyzing {vuln_type} for professional reporting...")
            ai_report = generate_ai_report(vuln_type, data)
            
            # حفظ التقرير النهائي في ملف Markdown
            report_file = os.path.join(final_reports_dir, f"FINAL_REPORT_{vuln_type}.md")
            with open(report_file, "w") as rf:
                rf.write(ai_report)
            
            all_findings += f"✅ *{vuln_type} CONFIRMED!*\n📍 Target: {domain_name}\n\n"

    # إرسال التنبيه النهائي للهاتف
    if all_findings:
        msg = f"🚨 *Hunter-V7 New Findings!* 🚨\n\n{all_findings}📂 Check your output folder for full AI reports."
        send_telegram_msg(msg)
        print("[✔] Alerts sent to Telegram!")
    else:
        print("[~] No critical bugs confirmed to report.")
