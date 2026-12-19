// The page host doesn't expose the browser's one-shot install event to WAC.
// Listen before the first frame; the control lives inside the coach's Settings view.
function installed() {
  document.documentElement.classList.add('installed');
  offerInstall(null);
}
let installRequest;
if (navigator.standalone || matchMedia('(display-mode: standalone)').matches) installed();
function offerInstall(request) {
  installRequest = request;
  document.documentElement.classList.toggle('installable', !!request);
}
window.addEventListener('beforeinstallprompt', event => {
  event.preventDefault();
  offerInstall(event);
});
window.addEventListener('appinstalled', installed);
document.addEventListener('click', event => {
  if (!installRequest || !event.target.closest('.install-app')) return;
  const request = installRequest;
  offerInstall(null);
  request.prompt().catch(() => {});
});
