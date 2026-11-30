const { validateRestApiUrl } = globalThis.ObsClient;
const { loadSettings, saveSettings } = globalThis.ObsStorage;

const fields = {
  vaultName: document.getElementById("vaultName"),
  webFolder: document.getElementById("webFolder"),
  xFolder: document.getElementById("xFolder"),
  defaultTags: document.getElementById("defaultTags"),
  deliveryMode: document.getElementById("deliveryMode"),
  uriBehavior: document.getElementById("uriBehavior"),
  restApiUrl: document.getElementById("restApiUrl"),
  restApiKey: document.getElementById("restApiKey"),
};
const statusEl = document.getElementById("status");

async function init() {
  const s = await loadSettings();
  for (const [k, el] of Object.entries(fields)) {
    el.value = s[k] ?? "";
  }
}

document.getElementById("save").addEventListener("click", async () => {
  try {
    const restApiUrl = validateRestApiUrl(fields.restApiUrl.value);
    await saveSettings({
      vaultName: fields.vaultName.value.trim(),
      webFolder: fields.webFolder.value.trim(),
      xFolder: fields.xFolder.value.trim(),
      defaultTags: fields.defaultTags.value.trim(),
      deliveryMode: fields.deliveryMode.value,
      uriBehavior: fields.uriBehavior.value,
      restApiUrl,
      restApiKey: fields.restApiKey.value.trim(),
    });
    fields.restApiUrl.value = restApiUrl;
    statusEl.textContent = "Settings saved.";
  } catch (err) {
    statusEl.textContent = err?.message || String(err);
  }
});

init();
