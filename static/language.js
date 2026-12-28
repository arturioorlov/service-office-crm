export const languages = {
  ru: { name: "Русский", locale: "ru-RU" },
  et: { name: "Eesti", locale: "et-EE" },
  en: { name: "English", locale: "en-GB" },
};

const preferenceKey = "service-office-language";

export function preferredLanguage() {
  try {
    const saved = localStorage.getItem(preferenceKey);
    if (Object.hasOwn(languages, saved)) return saved;
  } catch {
    // The browser may restrict access to storage.
  }
  const preferred = (navigator.languages?.length ? navigator.languages : [navigator.language])
    .map((locale) => locale?.toLowerCase().split("-")[0])
    .find((language) => Object.hasOwn(languages, language));
  return preferred || "en";
}

export function rememberLanguage(language) {
  try {
    localStorage.setItem(preferenceKey, language);
  } catch {
    // The current page can still use the selected language.
  }
}
