const text = document.querySelector('#text');
const counter = document.querySelector('#counter');
const checkButton = document.querySelector('#check');
const clearButton = document.querySelector('#clear');
const compoundButton = document.querySelector('#check-compounds');
let currentMode = 'spelling';
const copyButton = document.querySelector('#copy');
const status = document.querySelector('#status');
const preview = document.querySelector('#preview');
const details = document.querySelector('#details');
const compoundList = document.querySelector('#compound-list');
let requestId = 0;
let issues = [];

function updateCounter() {
  counter.textContent = `${text.value.length} / 20 000 merkkiä`;
  copyButton.disabled = !text.value.length;
}
function resetResults(message = 'Tulokset näkyvät tässä tarkistuksen jälkeen.') {
  issues = [];
  preview.replaceChildren();
  preview.hidden = true;
  details.replaceChildren();
  details.hidden = true;
  compoundList.replaceChildren();
  compoundList.hidden = true;
  status.textContent = message;
}
function showSuggestions(item, selectedButton = null) {
  for (const button of document.querySelectorAll('.marked-word')) {
    button.setAttribute('aria-pressed', String(button === selectedButton));
  }
  details.replaceChildren();
  const title = document.createElement('h3');
  title.textContent = item.type === 'compound'
    ? `Mahdollinen yhdyssana: ${item.word}`
    : `Korjausehdotukset: ${item.word}`;
  details.append(title);
  const description = document.createElement('p');
  description.className = 'muted';
  description.textContent = item.type === 'compound'
    ? 'Yhdistelmä on Voikon mukaan mahdollinen yhdyssana. Tarkista, sopiiko se lauseen merkitykseen.'
    : 'Valitse korjaus tai ohita tämä huomautus.';
  details.append(description);
  if (item.suggestions.length) {
    const list = document.createElement('div');
    list.className = 'suggestions';
    for (const suggestion of item.suggestions) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'suggestion-button';
      button.textContent = suggestion;
      button.addEventListener('click', () => applyCorrection(item, suggestion));
      list.append(button);
    }
    details.append(list);
  } else {
    const empty = document.createElement('p');
    empty.textContent = 'Voikko ei löytänyt korjausehdotuksia.';
    details.append(empty);
  }
  const ignore = document.createElement('button');
  ignore.type = 'button';
  ignore.className = 'secondary ignore-button';
  ignore.textContent = 'Ohita tämä huomautus';
  ignore.addEventListener('click', () => {
    issues = issues.filter(issue => issue !== item);
    renderPreview();
  });
  details.append(ignore);
  details.hidden = false;
}
function renderPreview() {
  preview.replaceChildren();
  details.replaceChildren();
  details.hidden = true;
  compoundList.replaceChildren();
  const chars = Array.from(text.value);
  // Preview cannot draw overlapping clickable spans. Prefer spelling, then
  // earliest and longest compound; all compound alternatives remain in list.
  const spelling = issues.filter(x => x.type !== 'compound').sort((a,b) => a.start-b.start);
  const compounds = issues.filter(x => x.type === 'compound').sort((a,b) => a.start-b.start || b.end-a.end);
  const ordered = [...spelling, ...compounds];
  const chosen = [];
  for (const item of ordered) {
    if (!Number.isInteger(item.start) || !Number.isInteger(item.end) ||
        item.start < 0 || item.end > chars.length || item.end <= item.start ||
        !Array.isArray(item.suggestions) ||
        chars.slice(item.start, item.end).join('') !== item.word) continue;
    if (chosen.some(other => item.start < other.end && other.start < item.end)) continue;
    chosen.push(item);
  }
  chosen.sort((a,b) => a.start-b.start);
  let position = 0;
  for (const item of chosen) {
    preview.append(document.createTextNode(chars.slice(position, item.start).join('')));
    const button = document.createElement('button');
    button.type = 'button';
    button.className = item.type === 'compound' ? 'marked-word compound' : 'marked-word';
    button.textContent = chars.slice(item.start, item.end).join('');
    button.setAttribute('aria-label', `${item.type === 'compound' ? 'Mahdollinen yhdyssana' : 'Mahdollinen kirjoitusvirhe'}: ${item.word}. Näytä ehdotukset.`);
    button.setAttribute('aria-pressed', 'false');
    button.addEventListener('click', () => {
      if (item.type === 'compound') {
        const matchingGroup = [...compoundList.querySelectorAll('.compound-group')].find(section =>
          Number(section.dataset.start) <= item.start && Number(section.dataset.end) >= item.end);
        if (matchingGroup && Number(matchingGroup.dataset.count) > 1) {
          matchingGroup.scrollIntoView({block: 'nearest', behavior: 'smooth'});
          matchingGroup.querySelector('.compound-options button')?.focus({preventScroll: true});
          return;
        }
      }
      showSuggestions(item, button);
    });
    preview.append(button);
    position = item.end;
  }
  preview.append(document.createTextNode(chars.slice(position).join('')));
  preview.hidden = false;
  if (compounds.length) {
    const groups = [];
    // A group contains suggestions whose character spans overlap, directly or
    // through another suggestion. No suggestions are deleted or auto-applied.
    for (const item of compounds) {
      const last = groups[groups.length - 1];
      if (last && item.start < last.end) {
        last.items.push(item);
        last.end = Math.max(last.end, item.end);
      } else {
        groups.push({end: item.end, items: [item]});
      }
    }
    const heading = document.createElement('h3');
    heading.textContent = `Mahdolliset yhdyssanat (${groups.length} kohtaa)`;
    compoundList.append(heading);
    const note = document.createElement('p');
    note.className = 'muted';
    note.textContent = `${compounds.length} ehdotusta yhteensä. Päällekkäiset vaihtoehdot on koottu yhteen. Mikään ehdotus ei ole automaattisesti ensisijainen.`;
    compoundList.append(note);
    const options = document.createElement('div');
    options.className = 'compound-groups';
    for (const group of groups) {
      const sorted = [...group.items].sort((a, b) =>
        a.start - b.start || a.end - b.end);
      const section = document.createElement('div');
      section.className = 'compound-group';
      section.dataset.start = String(Math.min(...sorted.map(item => item.start)));
      section.dataset.end = String(Math.max(...sorted.map(item => item.end)));
      section.dataset.count = String(sorted.length);
      if (sorted.length > 1) {
        const label = document.createElement('p');
        label.className = 'compound-group-label';
        label.textContent = `Päällekkäiset ehdotukset (${sorted.length}) – valitse tarkasteltava yhdistelmä:`;
        section.append(label);
      }
      const otherOptions = document.createElement('div');
      otherOptions.className = 'compound-options';
      for (const item of sorted) {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = `${item.word} → ${item.suggestions[0]}`;
        button.addEventListener('click', () => showSuggestions(item));
        otherOptions.append(button);
      }
      section.append(otherOptions);
      options.append(section);
    }
    compoundList.append(options);
  }
  compoundList.hidden = !compounds.length;
  const misspellings = spelling.length;
  status.textContent = issues.length
    ? (currentMode === 'compound'
      ? `Mahdollisia yhdyssanoja: ${compounds.length}. Valitse alleviivattu kohta tai ehdotus.`
      : `Mahdollisia kirjoitusvirheitä: ${misspellings}. Valitse alleviivattu kohta.`)
    : 'Kaikki löydetyt huomautukset on käsitelty. Voit tarkistaa tekstin uudelleen.';
}
function applyCorrection(item, suggestion) {
  const chars = Array.from(text.value);
  if (chars.slice(item.start, item.end).join('') !== item.word) {
    resetResults('Teksti on muuttunut. Tarkista se uudelleen.');
    return;
  }
  chars.splice(item.start, item.end - item.start, ...Array.from(suggestion));
  text.value = chars.join('');
  requestId++;
  updateCounter();
  // All offsets and overlapping suggestions must be recalculated after editing.
  resetResults('Korjaus tehty. Tarkistetaan päivitetty teksti...');
  runCheck(currentMode);
}
text.addEventListener('input', () => {
  requestId++;
  updateCounter();
  resetResults();
});
clearButton.addEventListener('click', () => {
  requestId++;
  text.value = '';
  updateCounter();
  resetResults();
  text.focus();
});
copyButton.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(text.value);
    copyButton.textContent = 'Kopioitu!';
    setTimeout(() => { copyButton.textContent = 'Kopioi teksti'; }, 1800);
  } catch {
    status.textContent = 'Kopiointi epäonnistui. Voit kopioida tekstin tekstikentästä.';
  }
});
async function runCheck(mode) {
  currentMode = mode;
  const original = text.value;
  const currentRequest = ++requestId;
  resetResults(mode === 'compound' ? 'Etsitään mahdollisia yhdyssanoja...' : 'Tarkistetaan oikeinkirjoitusta...');
  checkButton.disabled = true;
  compoundButton.disabled = true;
  try {
    const response = await fetch('/api/check', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: original, mode})
    });
    const result = await response.json();
    if (currentRequest !== requestId || text.value !== original) return;
    if (!response.ok) throw new Error(result.error || 'Tarkistus epäonnistui.');
    if (!Array.isArray(result.issues)) throw new Error('Palvelin palautti virheelliset tulokset.');
    issues = result.issues;
    if (!issues.length) {
      status.textContent = mode === 'compound'
        ? 'Mahdollisia yhdyssanoja ei löytynyt. Tämä ei takaa, että kaikki yhdyssanat ovat oikein.'
        : 'Mahdollisia kirjoitusvirheitä ei löytynyt.';
      return;
    }
    renderPreview();
  } catch (error) {
    if (currentRequest === requestId && text.value === original) {
      status.textContent = error.message || 'Yhteys palvelimeen epäonnistui.';
    }
  } finally {
    if (currentRequest === requestId) {
      checkButton.disabled = false;
      compoundButton.disabled = false;
    }
  }
}
checkButton.addEventListener('click', () => runCheck('spelling'));
compoundButton.addEventListener('click', () => runCheck('compound'));
updateCounter();
