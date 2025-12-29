import requests, sys, json, uuid, time, os
import concurrent.futures
from colorama import init, Fore, Style

# Clear screen
os.system('cls' if os.name == 'nt' else 'clear')
init(autoreset=True)

API = "https://zefame-free.com/api_free.php"

# HARD-CODED URLS
PROFILE_URL = "https://www.tiktok.com/@ezzrrashii_?_r=1&_t=ZS-92dCEfylNGm"
VIDEO_URL   = "https://vt.tiktok.com/ZS5NPaq6E/"

names = {
    229: "TikTok Views",
    228: "TikTok Followers",
    232: "TikTok Free Likes",
    235: "TikTok Free Shares",
    236: "TikTok Free Favorites"
}

# Load config
try:
    data = requests.get(f"{API}?action=config", timeout=10).json()
except Exception as e:
    print(f"{Fore.RED}Failed to load config: {e}")
    sys.exit()

services = data.get("data", {}).get("tiktok", {}).get("services", [])
if not services:
    print(f"{Fore.RED}No services found")
    sys.exit()

print(f"{Fore.CYAN}Available Services:{Style.RESET_ALL}")
for i, s in enumerate(services, 1):
    sid = s.get("id")
    name = names.get(sid, s.get("name", "").strip())
    status = f"{Fore.GREEN}[WORKING]" if s.get("available") else f"{Fore.RED}[DOWN]"
    print(f"{i}. {name} — {status}")

# Parse video ID
try:
    id_check = requests.post(
        API,
        data={"action": "checkVideoId", "link": VIDEO_URL},
        timeout=10
    ).json()
    VIDEO_ID = id_check.get("data", {}).get("videoId")
except Exception as e:
    print(f"{Fore.RED}Video ID check failed: {e}")
    sys.exit()

if not VIDEO_ID:
    print(f"{Fore.RED}Could not parse video ID")
    sys.exit()

print(f"\n{Fore.GREEN}Parsed Video ID: {VIDEO_ID}\n")

def run_service(service):
    sid = service.get("id")
    name = names.get(sid, service.get("name", "Unknown"))

    if not service.get("available"):
        print(f"{Fore.RED}[DOWN] {name}")
        return

    while True:
        try:
            if sid == 228:  # Followers
                link = PROFILE_URL
                vid = ""
            else:
                link = VIDEO_URL
                vid = VIDEO_ID

            r = requests.post(
                f"{API}?action=order",
                data={
                    "service": sid,
                    "link": link,
                    "uuid": str(uuid.uuid4()),
                    "videoId": vid
                },
                timeout=10
            ).json()

            if r.get("success"):
                print(f"{Fore.GREEN}[SUCCESS] {name}")
                next_time = r.get("data", {}).get("nextAvailable", time.time() + 10)
                sleep_for = max(10, float(next_time) - time.time())
                time.sleep(sleep_for)
            else:
                print(f"{Fore.YELLOW}[ERROR] {name}: {r.get('message')}")
                time.sleep(10)

        except Exception as e:
            print(f"{Fore.RED}[ERROR] {name}: {e}")
            time.sleep(15)

print(f"{Fore.CYAN}Starting services (Ctrl+C to stop)\n")

# LIMIT THREAD COUNT (important)
MAX_WORKERS = min(5, len(services))

try:
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for s in services:
            executor.submit(run_service, s)

    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print(f"\n{Fore.YELLOW}Stopped by user{Style.RESET_ALL}")
