// No button is focused on open, so a stray Enter cannot pick an address.
(async () => {
  const data = await messenger.runtime.sendMessage({ type: "load" });
  if (!data) {
    window.close();
    return;
  }
  document.getElementById("subject").textContent =
    data.subject || "(no subject)";

  const choose = async identityId => {
    await messenger.runtime.sendMessage({ type: "choose", identityId });
    window.close();
  };

  for (const { id, email } of data.identities) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.email = email;
    const address = document.createElement("strong");
    address.textContent = email;
    const detail = document.createElement("span");
    detail.textContent =
      id === data.current
        ? "In the From field now: send"
        : "Switch address and signature, then press Send again";
    button.append(address, detail);
    button.addEventListener("click", () => choose(id));
    document.getElementById("identities").append(button);
  }
  document
    .getElementById("cancel")
    .addEventListener("click", () => choose(null));
})();
