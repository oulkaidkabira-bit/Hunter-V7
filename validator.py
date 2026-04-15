import subprocess
import os
from config import PATHS, CONCURRENCY

def run_validator(domain_name):
    """
    محرك التأكيد النهائي: يأخذ الإشارات المحتملة ويستخدم أدوات متخصصة لتوثيق الثغرة.
    """
    print(f"\n[🛡️] PHASE 5: Engaging Final Validation for {domain_name}...")
    
    domain_dir = os.path.join("data", domain_name)
    vulnerable_log = os.path.join(domain_dir, "potential_vulns.txt")
    final_reports = os.path.join("output", domain_name)
    
    if not os.path.exists(final_reports):
        os.makedirs(final_reports)

    if not os.path.exists(vulnerable_log) or os.path.getsize(vulnerable_log) == 0:
        print("[~] No potential vulnerabilities to validate. Standby.")
        return

    # استخراج الروابط المحتملة حسب نوعها من ملف اللوغ
    signals = {"XSS": [], "SSRF": [], "LFI_RCE": [], "OPEN_REDIRECT": [], "IDOR_SQLI": []}
    
    with open(vulnerable_log, "r") as f:
        content = f.read().split("--- VULNERABILITY SIGNAL ---")
        for entry in content:
            if "Type: XSS" in entry:
                url = entry.split("URL: ")[1].split("\n")[0]
                signals["XSS"].append(url)
            elif "Type: SSRF" in entry:
                url = entry.split("URL: ")[1].split("\n")[0]
                signals["SSRF"].append(url)
            elif "Type: LFI_RCE" in entry:
                url = entry.split("URL: ")[1].split("\n")[0]
                signals["LFI_RCE"].append(url)

    # 1. التأكيد المتخصص لثغرات XSS (بواسطة Dalfox)
    if signals["XSS"]:
        print(f"[*] Validating {len(signals['XSS'])} XSS signals with Dalfox...")
        xss_input = os.path.join(domain_dir, "xss_to_validate.txt")
        with open(xss_input, "w") as f:
            f.write("\n".join(signals["XSS"]))
        
        dalfox_cmd = (
            f"{PATHS['DALFOX']} file {xss_input} --worker {CONCURRENCY} "
            f"--silence --output {os.path.join(final_reports, 'xss_confirmed.txt')}"
        )
        subprocess.run(dalfox_cmd, shell=True)

    # 2. التأكيد المتخصص لـ SSRF و LFI (بواسطة Nuclei)
    # نستخدم Nuclei هنا لأن لديه قوالب (Templates) ذكية جداً للتحقق من الملفات الحساسة
    others_input = os.path.join(domain_dir, "others_to_validate.txt")
    all_others = signals["SSRF"] + signals["LFI_RCE"]
    
    if all_others:
        print(f"[*] Validating {len(all_others)} SSRF/LFI signals with Nuclei...")
        with open(others_input, "w") as f:
            f.write("\n".join(all_others))
        
        nuclei_cmd = (
            f"{PATHS['NUCLEI']} -list {others_input} -t vulnerabilities/ -t exposures/ "
            f"-severity critical,high,medium -silent -o {os.path.join(final_reports, 'critical_confirmed.txt')}"
        )
        subprocess.run(nuclei_cmd, shell=True)

    # 3. فحص Subdomain Takeover (بواسطة Subjack)
    # يتم فحص الدومينات الجديدة التي تم اكتشافها في مرحلة الـ Recon
    new_subs = os.path.join(domain_dir, "new_subs.txt")
    if os.path.exists(new_subs) and os.path.getsize(new_subs) > 0:
        print("[*] Checking for Subdomain Takeover...")
        subjack_cmd = (
            f"{PATHS['SUBJACK']} -w {new_subs} -t 100 -timeout 30 -ssl "
            f"-o {os.path.join(final_reports, 'takeover_confirmed.txt')} -v"
        )
        subprocess.run(subjack_cmd, shell=True)

    print(f"[✔] Validation complete. Verified bugs are in: output/{domain_name}/")
