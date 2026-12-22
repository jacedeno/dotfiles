# Thunderbird: Sender Guard

One Zoho mailbox, several addresses. Sender Guard holds every outgoing message and asks which
address it goes from. Nothing leaves until an address is picked.

- **The address already in From:** the message is sent.
- **Another address:** From and the signature switch, and the message stays open. Press Send
  again; it does not ask twice.
- **Cancel, or closing the chooser:** nothing is sent. Any error in the add-on also cancels.

It asks again instead of sending by itself because Thunderbird keeps the editor read-only while
a send is held, so the signature cannot change until that send is cancelled.

## Install

Thunderbird (Flatpak `net.thunderbird.Thunderbird`) must be closed.

```
./install.py
./install.py --add-identity "Name <address>"
./install.py --signature address=signature.html
```

It backs up `prefs.js`, copies the add-on into the profile and sets
`extensions.autoDisableScopes` to 14 so it starts enabled. It makes no network requests and
covers only the Thunderbird it is installed in, not Zoho's web mail or phones.

## Test

`python3 -I test_sender_guard.py .` on a desktop with Thunderbird closed: a throwaway profile, a
fake SMTP server and a real send. Passed on 156 and 161 (2026-12-22).

| Machine | State |
|---|---|
| C2-B5 | Installed 2026-12-22 |
| ThinkPad T470 | Installs itself when Thunderbird is next closed (one-shot user unit, 2026-12-22) |
| BD-1 | Installed 2026-12-22, with the mail account set up (it asks for the password on first start) |
