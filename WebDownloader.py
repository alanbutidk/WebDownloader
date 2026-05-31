from pathlib import Path
from urllib.parse import urlparse
import importlib.util
import importlib
import json
import sys
import subprocess as s
import shutil
import argparse
import platform

if sys.platform == "win32":
	import ctypes
	kernel32 = ctypes.windll.kernel32
	kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)

def _FindActivePkgManager():
	pkg_managers = ["apt-get", "dnf", "pacman", "zypper", "apk", "yum"] # apt, fedora rhel, arch, openSUSE, alpine, Legacy RHEL CentOS
	for pm in pkg_managers:
		if shutil.which(pm) is not None:
			return pm

def _InstallMagicPackage():
	PkgManager = _FindActivePkgManager()
	if PkgManager == "apt-get":
		print("\x1b[31mapt detected! Installing package\x1b[0m")
		aptrun = s.run(["apt-get", "update", "-y", "&&", "apt-get", "install", "-y", "libmagic1", "python3-magic"], text=True, capture_output=True)
		if aptrun.returncode != 0:
			print(f"\x1b[31mError code is {aptrun.returncode}! As its not 0, its a error!\x1b[0m")
	elif PkgManager == "dnf":
		print("\x1b[31mdnf detected! Installing package\x1b[0m")
		dnfrun = s.run(["dnf", "install", "-y", "file-libs", "python3-magic"], text=True, capture_output=True)
		if dnfrun.returncode != 0:
			print(f"\x1b[31mError code is {dnfrun.returncode}! As its not 0, its a error!\x1b[0m")
	elif PkgManager == "pacman":
		print("\x1b[31mpacman detected! Installing package\x1b[0m")
		pacrun = s.run(["pacman", "-Sy", "--noconfirm", "file", "python-magic"], text=True, capture_output=True)
		if pacrun.returncode != 0:
			print(f"\x1b[31mError code is {pacrun.returncode}! As its not 0, its a error!\x1b[0m")
	elif PkgManager == "zypper":
		print("\x1b[31mzypper detected! Installing package\x1b[0m")
		zyprun = s.run(["zypper", "install", "-y", "file-magic", "python3-magic"], text=True, capture_output=True)
		if zyprun.returncode != 0:
			print(f"\x1b[31mError code is {zyprun.returncode}! As its not 0, its a error!\x1b[0m")
	elif PkgManager == "apk":
		print("\x1b[31mapk detected! Installing package\x1b[0m")
		apkrun = s.run(["apk", "add", "--no-cache", "file", "py3-magic"], text=True, capture_output=True)
		if apkrun.returncode != 0:
			print(f"\x1b[31mError code is {apkrun.returncode}! As its not 0, its a error!\x1b[0m")
	elif PkgManager == "yum":
		print("\x1b[31myum detected! Installing package\x1b[0m")
		yumrun = s.run(["yum", "install", "-y", "file-libs", "python3-magic"], text=True, capture_output=True)
		if yumrun.returncode != 0:
			print(f"\x1b[31mError code is {yumrun.returncode}! As its not 0, its a error!\x1b[0m")
	else:
		print(f"\x1b[31mNo supported package manager found! Install libmagic manually.\033[0m")

if "-v" not in sys.argv and "--version" not in sys.argv and "-h" not in sys.argv and "--help" not in sys.argv:
	DecidedMagicLibName = "python-magic"
	if platform.system() == "Windows":
		DecidedMagicLibName = "python-magic-bin"
	elif platform.system() == "Linux":
		_InstallMagicPackage()
	elif platform.system() == "Darwin":
		#now we suffer as there is no lib to easify installing py-magic
		install_mac = s.run(["brew", "install", "libmagic"], text=True, capture_output=True)
		if install_mac.returncode != 0:
			print(f"\x1b[31mInstallation error!\033[0m")
			sys.exit(1)
		DecidedMagicLibName = "python-magic"
	else:
		print(f"\x1b[31mOS: {platform.system()} was not recognised!\033[0m")

	pkg_names = ["puremagic", "beautifulsoup4", "ddgs", "requests", DecidedMagicLibName]

	_CACHE_FILE = Path(__file__).parent / ".webdownloader_pkgcache"

	def _AllPackagesInstalled(pkg_list):
		try:
			cache = json.loads(_CACHE_FILE.read_text())
			if set(cache.get("confirmed", [])) >= set(pkg_list):
				return True
		except Exception:
			pass
		return False

	def _WritePackageCache(pkg_list):
		try:
			_CACHE_FILE.write_text(json.dumps({"confirmed": list(pkg_list)}))
		except Exception:
			pass

	def _AddToPackageCache(item):
		try:
			cache = {}
			try:
				cache = json.loads(_CACHE_FILE.read_text())
			except Exception:
				pass
			confirmed = set(cache.get("confirmed", []))
			confirmed.add(item)
			_CACHE_FILE.write_text(json.dumps({"confirmed": list(confirmed)}))
		except Exception:
			pass

	def _PipInstall(package: str):
		piprun = s.run([sys.executable, "-m", "pip", "install", package], text=True, capture_output=True)
		if piprun.returncode != 0:
			print(f"\x1b[31mFailed to install {package}!\x1b[0m")
			print(piprun.stderr)
		else:
			print(f"\x1b[33mPackage: {package} successfully installed!\033[0m")

	if not _AllPackagesInstalled(pkg_names):
		for item in pkg_names:
			spec = importlib.util.find_spec(item)
			if spec is None:
				print(f"\x1b[31mPackage: {item} not found, Do you want to install it?\x1b[0m")
				try:
					a = input("Yes or no: ")
					if a.lower() == "no":
						print("\x1b[33mNot installing!\x1b[0m")
						raise SystemExit
					elif a.lower() == "yes":
						print("\x1b[33mInstalling package!\x1b[0m")
						_PipInstall(item)
						importlib.invalidate_caches()
					else:
						raise SystemExit
				except (ValueError, KeyboardInterrupt):
					print("\x1b[33mWrong Value or KeyboardInterrupt!\033[0m")
					raise SystemExit
			else:
				_AddToPackageCache(item)
		_WritePackageCache(pkg_names)

	try:
		import puremagic
		import ddgs as dg
		import requests
		from bs4 import BeautifulSoup
	except Exception as msg:
		print(f"\x1b[31mError: {msg}\033[0m")

	def CheckLinux(filepath):
		try:
			info = puremagic.from_file(filepath)
			return "ELF" in info
		except Exception:
			return False

downloadables = {
	"Linux": {
		"Executable": "",
		"Sys/Libs": [".so", ".conf", ".rpm", ".deb", ".ko"],
		"SelfExtractScripts": [".run", ".AppImage"],
		"TermScript": ".sh"
	},
	"Windows": {
		"Executables": [".exe", ".com", ".scr"],
		"Sys/Libs": [".dll", ".sys", ".efi", ".ax", ".ocx", ".drv", ".vxd"],
		"SelfExtractScript": ".msi",
		"TermScripts": [".bat", ".cmd", ".vbs", ".vbe", ".js", ".jse", ".wsf", ".psc1", ".ps1", ".psd1", ".psm1"],
		"WindowsRelated": [".wsh", ".msc", ".msp", ".mst", ".pif", ".sct", ".wsc", ".inf", ".reg"],
	},
	"Android": {
		"Packages": [".apk", ".apks", ".xapk", ".apkm"]
	},
	"Universal": {
		"Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".heic", ".heif", ".svg", ".tif", ".tiff", ".psd", ".ai"],
		"Videos": [".mp4", ".webm", ".ogv", ".mpg", ".mkv", ".mpeg", ".mov", ".avi"],
		"Audio": [".wav", ".aif", ".aiff", ".dsf", ".dff", ".pcm", ".flac", ".m4a", ".ape", ".wv", ".wma", ".mp3", ".aac", ".ogg", ".oga", ".opus", ".amr", ".mid", ".midi", ".mod"],
		"Compressed": [".gz", ".bs2", ".xz", ".zip", ".zipx", ".7z", ".rar", ".tar", ".tar.gz"],
		"Web": [".html", ".htm", ".hta", ".css", ".js"],
		"SourceCode": [".py", ".rb", ".php", ".pl", ".lua", ".tcl", ".r", ".jl", ".c", ".h", ".cpp", ".cc", ".cxx", ".hpp", ".rs", ".go", ".java", ".cs", ".swift", ".kt", ".ts", ".asm", ".s"]
	}
}

def _GetAllowedExtensions():
	exts = set()
	for category in downloadables.values():
		for val in category.values():
			if isinstance(val, list):
				for ext in val:
					exts.add(ext)
			elif isinstance(val, str) and val:
				exts.add(val)
	return exts

def _GetDDGSResult(Topic: str, Max: int):
	Links = []
	if Topic == "":
		print("\x1b[31mTopic is not given!\033[0m")
		return Links
	if Max == 0:
		print("\x1b[31mMax results not given!\033[0m")
		return Links
	with dg.DDGS() as ddgs:
		results = ddgs.text(Topic, max_results=Max)
		for result in results:
			Links.append(result['href'])
		return Links

def _VerifyLink(url: str):
	parsed = urlparse(url)
	ext = Path(parsed.path).suffix.lower()
	allowed = _GetAllowedExtensions()
	if ext in allowed:
		return True
	return False

def _DownloadFile(url: str, dest_folder: str = "."):
	parsed = urlparse(url)
	filename = Path(parsed.path).name
	if not filename:
		filename = "downloaded_file"
	dest = Path(dest_folder) / filename
	print(f"\x1b[33mDownloading: {url}\033[0m")
	try:
		response = requests.get(url, stream=True, timeout=30)
		if response.status_code == 200:
			with open(dest, "wb") as f:
				try:
					for chunk in response.iter_content(chunk_size=8192):
						f.write(chunk)
				except KeyboardInterrupt:
					print(f"\x1b[31mDownload interrupted! Partial file deleted: {dest}\033[0m")
					f.close()
					Path(dest).unlink(missing_ok=True)
					raise SystemExit
			print(f"\x1b[32mDownloaded to: {dest}\033[0m")
		else:
			print(f"\x1b[31mFailed to download. Status: {response.status_code}\033[0m")
	except SystemExit:
		raise
	except Exception as e:
		print(f"\x1b[31mDownload error: {e}\033[0m")
import time
import random
def ScrapeWebsite(Topic: str, Max: int):
	urls = _GetDDGSResult(Topic, Max)
	print(f"Getting info about website(s): {urls}!")
	user_agents = [
		'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
		'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0',
		'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15',
		'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
		'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/124.0.0.0 Safari/537.36'
	]
	GotResponse = []
	for url in urls:
		if _VerifyLink(url):
			GotResponse.append(url)
			continue
		try:
			headerss = {'User-Agent': random.choice(user_agents)}
			response = requests.get(url, headers=headerss, timeout=15)
			if response.status_code == 200:
				soup = BeautifulSoup(response.text, 'html.parser')
				results = soup.find_all('a', href=True)
				for tag in results:
					href = tag['href']
					if href.startswith("http") and _VerifyLink(href):
						GotResponse.append(href)
			elif response.status_code == 429:
				wait = int(response.headers.get("Retry-After", random.randint(10, 30)))
				print(f"\x1b[31mRate limited! Waiting {wait}s before continuing...\033[0m")
				time.sleep(wait)
			else:
				print(f"\x1b[31mFailed to get access the website. Error code: {response.status_code}\033[0m")
		except KeyboardInterrupt:
			print(f"\x1b[31mScraping interrupted!\033[0m")
			raise SystemExit
		except Exception as e:
			print(f"\x1b[31mError scraping {url}: {e}\033[0m")
		time.sleep(random.uniform(1.5, 4.0))
	return GotResponse

def ProcessAndDownload(Topic: str, Max: int, InstallLimit: int):
	links = ScrapeWebsite(Topic, Max)
	declined = 0
	downloaded = 0
	for link in links:
		if InstallLimit != 0 and downloaded >= InstallLimit:
			break
		if _VerifyLink(link):
			_DownloadFile(link)
			downloaded += 1
		else:
			declined += 1
	if declined > 0:
		print(f"\x1b[31m{declined} link(s) were unsupported or malicious format!\033[0m")
	print(f"\x1b[32m{downloaded} file(s) downloaded.\033[0m")

if __name__ == "__main__":
	parser = argparse.ArgumentParser(
		prog="WebDownloader",
		description="Scrapes the web for a topic and downloads verified file links.",
		epilog="License: GNU GPL v3+"
	)
	parser.add_argument(
		"-v", "--version",
		action="version",
		version="%(prog)s 1.0.0 - GNU GPL v3+"
	)
	parser.add_argument(
		"topic",
		metavar="topic",
		type=str,
		help="Search topic to scrape download links for (e.g. \"MyTopic\")"
	)
	parser.add_argument(
		"maxresult",
		metavar="IntMaxResults",
		type=int,
		help="Maximum number of search results to scrape"
	)
	parser.add_argument(
		"--install",
		metavar="Int",
		type=int,
		default=0,
		help="Maximum number of supported files to download (default: no limit)"
	)
	args = parser.parse_args()
	ProcessAndDownload(args.topic, args.maxresult, args.install)