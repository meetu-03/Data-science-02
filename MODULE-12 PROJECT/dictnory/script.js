const form = document.querySelector("#search-form");
const input = document.querySelector("#word-input");
const searchButton = document.querySelector("#search-button");
const emptyState = document.querySelector("#empty-state");
const resultCard = document.querySelector("#result-card");
const recentSearchesContainer = document.querySelector("#recent-searches");
const recentList = document.querySelector("#recent-list");
const suggestions = document.querySelectorAll(".suggestion");

const RECENTS_STORAGE_KEY = "wordwell.recent-searches";
const MAX_RECENT_SEARCHES = 6;
const canUseSpeechSynthesis =
  "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;
let currentUtterance = null;
let activePronounceButton = null;
let activeRequest = 0;
let recentSearches = loadRecentSearches();

form.addEventListener("submit", (event) => {
  event.preventDefault();
  searchWord(input.value);
});

suggestions.forEach((suggestion) => {
  suggestion.addEventListener("click", () => {
    input.value = suggestion.dataset.word;
    searchWord(input.value);
  });
});

renderRecentSearches();
input.focus();

async function searchWord(rawWord) {
  const word = rawWord.trim().replace(/\s+/g, " ").toLowerCase();
  stopSpeaking();

  if (!word) {
    activeRequest += 1;
    setLoading(false);
    showMessage("Enter a word", "Type an English word in the search box to look up its meaning.");
    input.focus();
    return;
  }

  input.value = word;
  addRecentSearch(word);
  const requestId = ++activeRequest;
  setLoading(true);
  showLoading(word);

  try {
    let response;
    try {
      response = await fetch(
        `https://api.dictionaryapi.dev/api/v2/entries/en/${encodeURIComponent(word)}`,
      );
    } catch (error) {
      if (requestId !== activeRequest) return;
      console.warn("Dictionary network request failed:", error);
      showMessage("Connection problem", "Check your internet connection and try again.");
      return;
    }

    if (requestId !== activeRequest) return;

    if (response.status === 404) {
      showMessage("Word not found", `We couldn’t find “${word}”. Check the spelling and try again.`);
      return;
    }

    if (!response.ok) {
      console.warn(`Dictionary API returned status ${response.status}.`);
      showMessage("Dictionary unavailable", "The dictionary service returned an unexpected response. Please try again.");
      return;
    }

    let entries;
    try {
      entries = await response.json();
    } catch (error) {
      if (requestId !== activeRequest) return;
      console.warn("Dictionary API returned invalid JSON:", error);
      showMessage("Unexpected response", "We couldn’t read the dictionary response. Please try again.");
      return;
    }

    if (requestId !== activeRequest) return;

    if (!isValidDictionaryResponse(entries)) {
      console.warn("Dictionary API returned an unexpected response shape:", entries);
      showMessage("Unexpected response", "The dictionary sent data in a format we couldn’t use. Please try again.");
      return;
    }

    renderEntries(entries);
  } finally {
    if (requestId === activeRequest) setLoading(false);
  }
}

function loadRecentSearches() {
  try {
    const savedSearches = window.localStorage.getItem(RECENTS_STORAGE_KEY);
    if (!savedSearches) return [];

    const parsedSearches = JSON.parse(savedSearches);
    if (!Array.isArray(parsedSearches) || !parsedSearches.every((word) => typeof word === "string")) {
      console.warn("Saved recent searches have an unexpected format.");
      return [];
    }

    return Array.from(new Set(parsedSearches.map((word) => word.trim().toLowerCase()).filter(Boolean)))
      .slice(0, MAX_RECENT_SEARCHES);
  } catch (error) {
    console.warn("Could not load recent searches:", error);
    return [];
  }
}

function addRecentSearch(word) {
  recentSearches = [word, ...recentSearches.filter((recentWord) => recentWord !== word)].slice(
    0,
    MAX_RECENT_SEARCHES,
  );
  renderRecentSearches();

  try {
    window.localStorage.setItem(RECENTS_STORAGE_KEY, JSON.stringify(recentSearches));
  } catch (error) {
    console.warn("Could not save recent searches:", error);
  }
}

function renderRecentSearches() {
  recentList.replaceChildren();
  recentSearches.forEach((word) => {
    const button = document.createElement("button");
    button.className = "recent-word";
    button.type = "button";
    button.textContent = word;
    button.addEventListener("click", () => {
      input.value = word;
      searchWord(word);
    });
    recentList.append(button);
  });
  recentSearchesContainer.hidden = recentSearches.length === 0;
}

function isValidDictionaryResponse(entries) {
  return (
    Array.isArray(entries) &&
    entries.length > 0 &&
    entries.every(
      (entry) =>
        entry &&
        typeof entry === "object" &&
        typeof entry.word === "string" &&
        (entry.phonetic === undefined || typeof entry.phonetic === "string") &&
        (entry.phonetics === undefined ||
          (Array.isArray(entry.phonetics) &&
            entry.phonetics.every(
              (phonetic) =>
                phonetic &&
                typeof phonetic === "object" &&
                (phonetic.text === undefined || typeof phonetic.text === "string") &&
                (phonetic.audio === undefined || typeof phonetic.audio === "string"),
            ))) &&
        Array.isArray(entry.meanings) &&
        entry.meanings.length > 0 &&
        entry.meanings.every(
          (meaning) =>
            meaning &&
            typeof meaning === "object" &&
            (meaning.partOfSpeech === undefined || typeof meaning.partOfSpeech === "string") &&
            (meaning.synonyms === undefined ||
              (Array.isArray(meaning.synonyms) &&
                meaning.synonyms.every((synonym) => typeof synonym === "string"))) &&
            Array.isArray(meaning.definitions) &&
            meaning.definitions.length > 0 &&
            meaning.definitions.every(
              (definition) =>
                definition &&
                typeof definition === "object" &&
                typeof definition.definition === "string" &&
                (definition.example === undefined || typeof definition.example === "string") &&
                (definition.synonyms === undefined ||
                  (Array.isArray(definition.synonyms) &&
                    definition.synonyms.every((synonym) => typeof synonym === "string"))),
            ),
        ),
    )
  );
}

function renderEntries(entries) {
  const entry = entries[0];
  const phonetics = collectPhonetics(entries);

  resultCard.replaceChildren();

  const header = document.createElement("div");
  header.className = "result-header";

  const wordGroup = document.createElement("div");
  const title = document.createElement("h2");
  title.className = "word-title";
  title.textContent = entry.word || input.value.trim();
  wordGroup.append(title);

  const pronounceButton = document.createElement("button");
  pronounceButton.className = "pronounce-button";
  pronounceButton.type = "button";
  const word = entry.word || input.value.trim();
  pronounceButton.dataset.word = word;
  pronounceButton.setAttribute(
    "aria-label",
    canUseSpeechSynthesis ? `Pronounce ${word}` : "Speech pronunciation is not supported in this browser",
  );
  pronounceButton.setAttribute("aria-pressed", "false");
  pronounceButton.title = canUseSpeechSynthesis
    ? "Hear pronunciation"
    : "Speech pronunciation is not supported in this browser";
  pronounceButton.disabled = !canUseSpeechSynthesis;
  pronounceButton.innerHTML =
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4V5Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M15.5 8.5a5 5 0 0 1 0 7m3-10a9 9 0 0 1 0 13" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>';
  pronounceButton.addEventListener("click", () => pronounce(word, pronounceButton));
  header.append(wordGroup, pronounceButton);
  if (!canUseSpeechSynthesis) {
    const unavailableMessage = document.createElement("span");
    unavailableMessage.className = "pronunciation-unavailable";
    unavailableMessage.textContent = "Speech playback isn’t supported in this browser.";
    wordGroup.append(unavailableMessage);
  }
  resultCard.append(header);

  if (phonetics.length) {
    const phoneticSection = document.createElement("section");
    phoneticSection.className = "dictionary-section phonetics-section";
    const heading = createSectionHeading("Phonetics");
    const phoneticList = document.createElement("div");
    phoneticList.className = "phonetic-list";
    phonetics.forEach((phonetic) => {
      const item = document.createElement("span");
      item.className = "phonetic-item";
      item.textContent = phonetic;
      phoneticList.append(item);
    });
    phoneticSection.append(heading, phoneticList);
    resultCard.append(phoneticSection);
  }

  const meaningsSection = document.createElement("section");
  meaningsSection.className = "dictionary-section meanings-section";
  meaningsSection.append(createSectionHeading("Meanings"));
  const meaningList = document.createElement("div");
  meaningList.className = "meaning-list";

  entries.forEach((entry) => {
    entry.meanings.forEach((meaning) => {
      const definitions = meaning.definitions || [];
      if (!definitions.length) return;

      const meaningItem = document.createElement("div");
      meaningItem.className = "meaning-item";

      const partOfSpeech = document.createElement("span");
      partOfSpeech.className = "part-of-speech";
      partOfSpeech.textContent = meaning.partOfSpeech || "Meaning";

      const list = document.createElement("ol");
      list.className = "definition-list";

      definitions.forEach((definition) => {
        const item = document.createElement("li");
        item.className = "definition-item";
        item.append(document.createTextNode(definition.definition || "No definition provided."));
        list.append(item);
      });

      meaningItem.append(partOfSpeech, list);
      meaningList.append(meaningItem);
    });
  });
  meaningsSection.append(meaningList);
  resultCard.append(meaningsSection);

  const examples = collectExamples(entries);
  if (examples.length) {
    const examplesSection = document.createElement("section");
    examplesSection.className = "dictionary-section examples-section";
    examplesSection.append(createSectionHeading("Examples"));
    const exampleList = document.createElement("ul");
    exampleList.className = "example-list";
    examples.forEach((exampleText) => {
      const example = document.createElement("li");
      example.textContent = `“${exampleText}”`;
      exampleList.append(example);
    });
    examplesSection.append(exampleList);
    resultCard.append(examplesSection);
  }

  const synonyms = collectSynonyms(entries);
  if (synonyms.length) {
    const synonymSection = document.createElement("section");
    synonymSection.className = "dictionary-section synonyms-section";
    synonymSection.append(createSectionHeading("Synonyms"));
    const synonymList = document.createElement("div");
    synonymList.className = "synonyms";

    synonyms.forEach((synonym) => {
      const tag = document.createElement("span");
      tag.className = "synonym";
      tag.textContent = synonym;
      synonymList.append(tag);
    });
    synonymSection.append(synonymList);
    resultCard.append(synonymSection);
  }

  emptyState.hidden = true;
  resultCard.hidden = false;
}

function createSectionHeading(text) {
  const heading = document.createElement("h3");
  heading.className = "section-heading";
  heading.textContent = text;
  return heading;
}

function collectPhonetics(entries) {
  const found = new Set();
  entries.forEach((entry) => {
    if (entry.phonetic) found.add(entry.phonetic);
    (entry.phonetics || []).forEach((phonetic) => {
      if (phonetic.text) found.add(phonetic.text);
    });
  });
  return Array.from(found);
}

function collectExamples(entries) {
  const examples = [];
  entries.forEach((entry) => {
    entry.meanings.forEach((meaning) => {
      meaning.definitions.forEach((definition) => {
        if (definition.example) examples.push(definition.example);
      });
    });
  });
  return examples;
}

function collectSynonyms(entries) {
  const found = new Set();
  entries.forEach((entry) => {
    (entry.meanings || []).forEach((meaning) => {
      (meaning.synonyms || []).forEach((synonym) => found.add(synonym));
      (meaning.definitions || []).forEach((definition) => {
        (definition.synonyms || []).forEach((synonym) => found.add(synonym));
      });
    });
  });
  return Array.from(found);
}

function pronounce(word, button) {
  if (!canUseSpeechSynthesis) return;
  if (activePronounceButton === button) {
    stopSpeaking();
    return;
  }

  stopSpeaking();
  const utterance = new SpeechSynthesisUtterance(word);
  const voices = window.speechSynthesis.getVoices();
  const englishVoice =
    voices.find((voice) => /^en[-_]us\b/i.test(voice.lang)) ||
    voices.find((voice) => /^en[-_]gb\b/i.test(voice.lang)) ||
    voices.find((voice) => /^en(?:[-_]|$)/i.test(voice.lang));

  utterance.lang = englishVoice ? englishVoice.lang : "en-US";
  if (englishVoice) utterance.voice = englishVoice;
  utterance.onend = () => finishSpeaking(utterance);
  utterance.onerror = (event) => {
    finishSpeaking(utterance);
    if (event.error !== "canceled" && event.error !== "interrupted") {
      console.warn("Speech synthesis failed:", event.error);
    }
  };

  currentUtterance = utterance;
  activePronounceButton = button;
  button.classList.add("is-speaking");
  button.setAttribute("aria-pressed", "true");
  button.setAttribute("aria-label", `Stop pronouncing ${word}`);
  button.title = "Stop pronunciation";
  window.speechSynthesis.speak(utterance);
}

function finishSpeaking(utterance) {
  if (currentUtterance !== utterance) return;
  activePronounceButton.classList.remove("is-speaking");
  activePronounceButton.setAttribute("aria-pressed", "false");
  activePronounceButton.setAttribute("aria-label", `Pronounce ${activePronounceButton.dataset.word}`);
  activePronounceButton.title = "Hear pronunciation";
  activePronounceButton = null;
  currentUtterance = null;
}

function stopSpeaking() {
  if (canUseSpeechSynthesis) window.speechSynthesis.cancel();
  if (!activePronounceButton) {
    currentUtterance = null;
    return;
  }

  activePronounceButton.classList.remove("is-speaking");
  activePronounceButton.setAttribute("aria-pressed", "false");
  activePronounceButton.setAttribute("aria-label", `Pronounce ${activePronounceButton.dataset.word}`);
  activePronounceButton.title = "Hear pronunciation";
  activePronounceButton = null;
  currentUtterance = null;
}

function showMessage(title, description) {
  const message = document.createElement("div");
  message.className = "message";
  const heading = document.createElement("strong");
  heading.textContent = title;
  const copy = document.createElement("span");
  copy.textContent = description;
  message.append(heading, copy);
  resultCard.replaceChildren(message);
  emptyState.hidden = true;
  resultCard.hidden = false;
}

function showLoading(word) {
  const loading = document.createElement("div");
  loading.className = "loading-message";
  loading.setAttribute("role", "status");

  const spinner = document.createElement("span");
  spinner.className = "loading-spinner";
  spinner.setAttribute("aria-hidden", "true");

  const message = document.createElement("span");
  message.textContent = `Looking up “${word}”…`;
  loading.append(spinner, message);

  resultCard.replaceChildren(loading);
  emptyState.hidden = true;
  resultCard.hidden = false;
}

function setLoading(isLoading) {
  searchButton.disabled = isLoading;
  searchButton.classList.toggle("is-loading", isLoading);
  searchButton.querySelector("span").textContent = isLoading ? "Searching…" : "Search";
  input.setAttribute("aria-busy", String(isLoading));
}
