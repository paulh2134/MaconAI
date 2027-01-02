// How the Contracts search decides what matches.

// Everyday words, and how county records say the same thing.
const ALSO = {
  trash: ["solid waste", "landfill"], garbage: ["solid waste", "landfill"], dump: ["landfill"],
  police: ["sheriff", "law enforcement"], cop: ["sheriff", "law enforcement"],
  paving: ["resurfac", "asphalt"], pave: ["paving", "resurfac", "asphalt"], repave: ["paving", "resurfac", "asphalt"],
  street: ["road"], road: ["street"], lawyer: ["attorney", "legal"], homeless: ["unhoused"], unhoused: ["homeless"],
  ga: ["georgia"],
};

const words = (text) => text.toLowerCase().replace(/[’']/g, "").replace(/(\d),(?=\d{3})/g, "$1").match(/[a-z0-9]+/g) ?? [];
const single = (word) => (word.length > 4 && word.endsWith("ies") ? word.slice(0, -3) : word.length > 3 && /[^s]s$/.test(word) ? word.slice(0, -1) : word);
const choices = (word) => [single(word), ...(ALSO[single(word)] ?? [])];
const has = (text, word) => choices(word).some((choice) => text.includes(` ${choice}`));
const plain = (text) => ` ${words(text).join(" ")}`;

// True when every word of the query, or another way of saying it, starts a word in the text.
export function finds(text, query) {
  const searched = plain(text);
  return words(query).every((word) => has(searched, word));
}

// The text in pieces, each marked true if it is part of a match.
export function highlight(text, query) {
  const wanted = words(query).flatMap(choices).map((choice) => (/^\d+$/.test(choice) ? [...choice].join(",?") : choice.replace(/ /g, "[^a-z0-9]+")));
  if (!wanted.length) return [[text, false]];
  const parts = [];
  let end = 0;
  for (const match of text.matchAll(new RegExp(`(^|[^a-z0-9])((?:${wanted.join("|")})[a-z0-9]*)`, "gi"))) {
    const start = match.index + match[1].length;
    if (start > end) parts.push([text.slice(end, start), false]);
    end = start + match[2].length;
    parts.push([match[2], true]);
  }
  if (end < text.length) parts.push([text.slice(end), false]);
  return parts;
}

// Single-letter slips between two words: missing, extra, wrong or swapped.
function slips(a, b) {
  const rows = [Array.from({ length: b.length + 1 }, (_, j) => j)];
  for (let i = 1; i <= a.length; i++) {
    rows[i] = [i];
    for (let j = 1; j <= b.length; j++) {
      rows[i][j] = Math.min(rows[i - 1][j] + 1, rows[i][j - 1] + 1, rows[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) rows[i][j] = Math.min(rows[i][j], rows[i - 2][j - 2] + 1);
    }
  }
  return rows[a.length][b.length];
}

// A respelled query that does find something, or null.
export function suggest(query, texts) {
  const searched = texts.map(plain), count = new Map();
  for (const text of searched) for (const word of new Set(text.trim().split(" "))) count.set(word, (count.get(word) ?? 0) + 1);
  const fixed = words(query).map((word) => {
    if (word.length < 5 || searched.some((text) => has(text, word))) return word;
    const near = [...count.keys()].filter((other) => other[0] === word[0] && /^[a-z]+$/.test(other))
      .map((other) => [other, slips(word, other)]).filter(([, n]) => n <= (word.length > 7 ? 2 : 1));
    near.sort((a, b) => a[1] - b[1] || count.get(b[0]) - count.get(a[0]));
    return near[0]?.[0] ?? word;
  }).join(" ");
  return fixed !== words(query).join(" ") && texts.some((text) => finds(text, fixed)) ? fixed : null;
}

// A typed amount as a number: "50,000", "$50k", "1.5 million". Empty is null, and anything unreadable is NaN.
export function money(typed) {
  const text = typed.toLowerCase().replace(/[$,\s]/g, "");
  if (!text) return null;
  const [, digits, size] = text.match(/^(\d+\.?\d*|\.\d+)(k|thousand|m|million)?$/) ?? [];
  return digits ? Number(digits) * (!size ? 1 : size === "k" || size === "thousand" ? 1e3 : 1e6) : NaN;
}

// True when an amount is in the range, in whole dollars as the page shows them. A missing limit is null.
export function within(amount, low, high) {
  if (low === null && high === null) return true;
  if (amount === null) return false;
  if (low !== null && high !== null && low > high) [low, high] = [high, low];
  return (low === null || Math.round(amount) >= low) && (high === null || Math.round(amount) <= high);
}
