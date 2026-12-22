#!/usr/bin/env python3
"""Install Sender Guard into this machine's Thunderbird (Flatpak) profile.

Thunderbird must be closed: it rewrites prefs.js when it exits.

  ./install.py                                    add-on only
  ./install.py --add-identity "Name <a@b.com>"    also add an address to the default account
  ./install.py --signature a@b.com=signature.html also set that address's HTML signature
"""
import argparse, configparser, email.utils, json, re, shutil, subprocess, sys, time, zipfile
from pathlib import Path

ADDON_ID = "sender-guard@geekendzone.com"
HERE = Path(__file__).resolve().parent
ROOT = Path.home() / ".var/app/net.thunderbird.Thunderbird/.thunderbird"
PREF = re.compile(r'^user_pref\("([^"]+)", (.*)\);$')


def find_profile():
    ini = configparser.ConfigParser()
    ini.read(ROOT / "profiles.ini")
    for section in ini.sections():
        if section.startswith("Install"):
            return ROOT / ini[section]["Default"]
    sys.exit(f"no Thunderbird profile found in {ROOT}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--add-identity", action="append", default=[], metavar="'NAME <ADDRESS>'")
    parser.add_argument("--signature", action="append", default=[], metavar="ADDRESS=FILE")
    args = parser.parse_args()

    if subprocess.run(["pgrep", "-x", "thunderbird"], stdout=subprocess.DEVNULL).returncode == 0:
        sys.exit("Thunderbird is running: close it first")
    profile = args.profile or find_profile()
    prefs_file = profile / "prefs.js"
    lines = prefs_file.read_text(encoding="utf-8").splitlines()
    prefs = {m[1]: json.loads(m[2]) for m in map(PREF.match, lines) if m}
    changes = {}

    def get(name, default=None):
        return changes.get(name, prefs.get(name, default))

    def identities():
        found = {}
        for account in get("mail.accountmanager.accounts", "").split(","):
            for key in filter(None, (get(f"mail.account.{account}.identities") or "").split(",")):
                found[get(f"mail.identity.{key}.useremail", "").lower()] = key
        return found

    # 14 = every scope except the profile: an add-on file in this profile starts enabled.
    changes["extensions.autoDisableScopes"] = 14

    for text in args.add_identity:
        name, address = email.utils.parseaddr(text)
        if not address:
            sys.exit(f"not an address: {text}")
        if address.lower() in identities():
            print(f"identity already there: {address}")
            continue
        account = get("mail.accountmanager.defaultaccount")
        keys = get(f"mail.account.{account}.identities").split(",")
        used = {int(m[1]) for m in (re.match(r"mail\.identity\.id(\d+)\.", n) for n in {**prefs, **changes}) if m}
        new = f"id{max(used) + 1}"
        for suffix in ("draft_folder", "drafts_folder_picker_mode", "fcc_folder", "fcc_folder_picker_mode",
                       "stationery_folder", "tmpl_folder_picker_mode", "smtpServer", "reply_on_top"):
            value = get(f"mail.identity.{keys[0]}.{suffix}")
            if value is not None:
                changes[f"mail.identity.{new}.{suffix}"] = value
        changes[f"mail.identity.{new}.fullName"] = name
        changes[f"mail.identity.{new}.useremail"] = address
        changes[f"mail.identity.{new}.valid"] = True
        changes[f"mail.account.{account}.identities"] = ",".join(keys + [new])
        print(f"identity added: {address} ({new})")

    for item in args.signature:
        address, _, path = item.partition("=")
        key = identities().get(address.lower())
        if not key:
            sys.exit(f"no identity for {address}")
        changes[f"mail.identity.{key}.htmlSigText"] = Path(path).expanduser().read_text(encoding="utf-8").strip()
        changes[f"mail.identity.{key}.htmlSigFormat"] = True
        changes[f"mail.identity.{key}.attach_signature"] = False
        print(f"signature set: {address}")

    backup = prefs_file.with_name(f"prefs.js.bak-{time.strftime('%Y-%m-%d-%H%M%S')}")
    shutil.copy2(prefs_file, backup)
    kept = [l for l in lines if not ((m := PREF.match(l)) and m[1] in changes)]
    kept += [f'user_pref("{k}", {json.dumps(v, ensure_ascii=False)});' for k, v in changes.items()]
    prefs_file.write_text("\n".join(kept) + "\n", encoding="utf-8")

    target = profile / "extensions" / f"{ADDON_ID}.xpi"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as xpi:
        for source in sorted((HERE / "sender-guard").iterdir()):
            xpi.write(source, source.name)
    print(f"add-on installed in {profile}\nprefs backup: {backup.name}")


if __name__ == "__main__":
    main()
