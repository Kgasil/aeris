'use strict';

const languageButtons = [...document.querySelectorAll('[data-language]')];
const primary = new Map();
for (const item of document.querySelectorAll('[data-t], [data-a]')) {
  const attribute = item.hasAttribute('data-a') ? 'aria-label' : null;
  const key = item.dataset.a || item.dataset.t;
  primary.set(key, attribute ? item.getAttribute(attribute) : item.textContent);
}
primary.set('title', document.title);

const form = document.querySelector('#feedback');
const area = document.querySelector('#area');
const message = document.querySelector('#message');
const preview = document.querySelector('#preview');
const previewText = document.querySelector('#preview-text');
const previewTitle = document.querySelector('#preview-title');
const feedbackStatus = document.querySelector('#feedback-status');
let activeLanguage = 'pt-BR';

function localized(key) {
  return AERIS_COPY[activeLanguage][key] ?? primary.get(key);
}

function draftText() {
  return localized('feedbackArea') + ': ' + area.selectedOptions[0].textContent
    + '\n\n' + message.value.trim();
}

function switchLanguage(language) {
  if (!Object.hasOwn(AERIS_COPY, language)) return;
  activeLanguage = language;
  document.documentElement.lang = language;
  document.title = localized('title');
  for (const item of document.querySelectorAll('[data-t]')) {
    item.textContent = localized(item.dataset.t);
  }
  for (const item of document.querySelectorAll('[data-a]')) {
    item.setAttribute('aria-label', localized(item.dataset.a));
  }
  for (const button of languageButtons) {
    button.setAttribute('aria-pressed', String(button.dataset.language === language));
  }
  if (!preview.hidden) previewText.textContent = draftText();
  feedbackStatus.textContent = '';
}

for (const button of languageButtons) {
  button.disabled = false;
  button.addEventListener('click', () => {
    switchLanguage(button.dataset.language);
    const url = new URL(location.href);
    if (activeLanguage === 'pt-BR') url.searchParams.delete('lang');
    else url.searchParams.set('lang', activeLanguage);
    history.replaceState(null, '', url);
  });
}
switchLanguage(new URL(location.href).searchParams.get('lang') || 'pt-BR');

document.querySelector('#review').disabled = false;
form.addEventListener('input', () => {
  preview.hidden = true;
  previewText.textContent = '';
  feedbackStatus.textContent = '';
});
form.addEventListener('submit', (event) => {
  event.preventDefault();
  if (!message.value.trim()) {
    feedbackStatus.textContent = localized('feedbackEmpty');
    message.focus();
    return;
  }
  previewText.textContent = draftText();
  preview.hidden = false;
  feedbackStatus.textContent = localized('feedbackReady');
  previewTitle.focus();
});
document.querySelector('#copy').addEventListener('click', async () => {
  if (preview.hidden) return;
  try {
    await navigator.clipboard.writeText(previewText.textContent);
    feedbackStatus.textContent = localized('feedbackCopied');
  } catch {
    previewText.focus();
    feedbackStatus.textContent = localized('feedbackCopyFailed');
  }
});
