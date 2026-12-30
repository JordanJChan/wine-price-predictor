const form = document.querySelector('.panel');
document.querySelector('#help').onclick = () => document.querySelector('dialog').showModal();
const alertBox = document.querySelector('[role="alert"]');
if (alertBox) alertBox.focus();

for (const input of form.querySelectorAll('[list]')) {
  let timer;
  function suggest() {
    clearTimeout(timer);
    const value = input.value;
    timer = setTimeout(async () => {
      try {
        const response = await fetch('/suggest/' + input.name + '?q=' + encodeURIComponent(value));
        if (!response.ok) return;
        const choices = await response.json();
        if (input.value === value) input.list.replaceChildren(...choices.map(v => new Option(v, v)));
      } catch {
        // Free text still works when suggestions are unavailable.
      }
    }, 120);
  }
  input.addEventListener('input', suggest);
  input.addEventListener('focus', suggest);
}
