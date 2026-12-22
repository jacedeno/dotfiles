// Holds each send until the user picks an identity. Fails closed: closing the
// chooser, or any error, cancels the send and leaves the compose window open.

const pending = new Map(); // chooser window id -> { data, resolve }

async function listIdentities() {
  const accounts = await messenger.accounts.list(false);
  return accounts.flatMap(account =>
    account.identities.map(({ id, email }) => ({ id, email }))
  );
}

async function ask(data) {
  const win = await messenger.windows.create({
    type: "popup",
    url: "choose.html",
    width: 480,
    height: 250 + 62 * data.identities.length,
    allowScriptsToClose: true,
  });
  return new Promise(resolve => pending.set(win.id, { data, resolve }));
}

function settle(windowId, identityId) {
  const entry = pending.get(windowId);
  if (entry) {
    pending.delete(windowId);
    entry.resolve(identityId);
  }
}

messenger.windows.onRemoved.addListener(windowId => settle(windowId, null));

messenger.runtime.onMessage.addListener(async (message, sender) => {
  const windowId = sender.tab.windowId;
  if (message.type === "load") {
    // The page can ask before windows.create() has returned to ask().
    for (let i = 0; i < 100 && !pending.has(windowId); i++) {
      await new Promise(done => setTimeout(done, 20));
    }
    return pending.get(windowId)?.data ?? null;
  }
  if (message.type === "choose") {
    settle(windowId, message.identityId);
  }
  return null;
});

// Compose tab id -> identity already chosen for that message, good for one send.
const chosen = new Map();
messenger.tabs.onRemoved.addListener(tabId => chosen.delete(tabId));

messenger.compose.onBeforeSend.addListener(async (tab, details) => {
  try {
    const approved = chosen.get(tab.id);
    chosen.delete(tab.id);
    if (approved === details.identityId) {
      return {};
    }

    const identityId = await ask({
      identities: await listIdentities(),
      current: details.identityId,
      subject: details.subject,
    });
    if (identityId === details.identityId) {
      return {};
    }
    if (identityId) {
      // The editor is read-only until this send is cancelled, and a read-only
      // editor keeps the old signature. So cancel, switch, and let the user
      // press Send again. Sending from here would turn "Send Later" into "Send".
      setTimeout(async () => {
        await messenger.compose.setComposeDetails(tab.id, { identityId });
        chosen.set(tab.id, identityId);
      }, 100);
    }
    return { cancel: true };
  } catch (error) {
    console.error("Sender Guard cancelled the send:", error);
    return { cancel: true };
  }
});
