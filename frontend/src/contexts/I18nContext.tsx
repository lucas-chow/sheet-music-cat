/**
 * The languages the interface speaks.
 *
 * The chrome goes through `t(key)` (DEV-UI-17); the score data keeps its own
 * language and is never translated (the override in
 * `docs/project/overrides.md`).
 */

import { createContext, useCallback, useContext, useMemo, useState } from "react";
import type { ReactNode } from "react";

/** The languages the interface is offered in. */
export type Language = "en" | "zh-HK";

/** The message catalogue: one key per string of the interface. */
const MESSAGES: Record<Language, Record<string, string>> = {
  en: {
    "app.title": "Sheet Music Studio",
    "app.export": "Export",
    "app.loading": "Loading",
    "app.backToLibrary": "Back to the library",
    "app.theme": "Change the theme",
    "app.language": "Change the language",
    "app.lightTheme": "The light theme",
    "app.darkTheme": "The dark theme",
    "app.english": "English",
    "app.chinese": "繁體中文",
    "library.title": "Score library",
    "library.subtitle": "Every score you have imported",
    "library.upload": "Upload a score",
    "library.uploading": "Uploading…",
    "library.empty": "No scores yet",
    "library.emptyHint": "Upload a PDF or a picture of a printed score to begin.",
    "library.error": "The library could not be loaded",
    "library.loading": "Loading the library",
    "library.scoreCount": "{count} scores",
    "library.notation.staff": "Staff",
    "library.notation.numbered": "Numbered",
    "library.measures": "{count} measures",
    "library.open": "Open",
    "score.title": "Score",
    "score.notFound": "That score could not be found",
    "score.loading": "Loading the score",
    "score.view.staff": "Staff",
    "score.view.numbered": "Numbered",
    "score.view.both": "Both",
    "score.view.label": "The notation to show",
    "score.annotate": "Annotate",
    "score.annotateStop": "Stop annotating",
    "score.draw": "Draw",
    "score.clearDrawings": "Clear the marks ({count})",
    "score.drawStop": "Stop drawing",
    "score.lyrics": "Lyrics",
    "score.correction": "Corrections",
    "score.notes": "Notes",
    "score.practice": "Practice",
    "score.undo": "Undo",
    "score.redo": "Redo",
    "score.saving": "Saving…",
    "score.saved": "Saved",
    "score.empty": "This score is empty",
    "score.transpose": "Transpose",
    "score.transposeAmount": "{count} semitones",
    "score.keySharpen": "Sharpen the key",
    "score.keyFlatten": "Flatten the key",
    "score.instrument": "The instrument",
    "score.instrumentAltoSax": "Alto sax",
    "score.instrumentGuitar": "Guitar",
    "score.instrumentFlute": "Flute",
    "score.instrumentPiano": "Piano",
    "score.sounding": "As it sounds",
    "score.range": "Does it fit the instrument?",
    "score.rangeFits": "It fits",
    "score.rangeDoesNotFit": "It does not fit — try {count} semitones",
    "score.originalKey": "Original key",
    "score.rename": "Rename the score",
    "score.playingKey": "Playing in",
    "score.transposeReset": "Reset",
    "score.transposeDown": "− semitone",
    "score.transposeUp": "+ semitone",
    "score.pickTargetKey": "Pick the key to play in",
    "score.instrumentFor": "Show for which instrument",
    "score.instrumentHint": "A transposing instrument reads a different pitch from the page than it sounds.",
    "score.displayContent": "What to show",
    "score.chords": "Chords",
    "player.play": "Play",
    "player.stop": "Stop",
    "player.tempo": "Tempo",
    "player.metronome": "Metronome",
    "player.countIn": "Count-in",
    "player.loop": "A-B loop",
    "player.previousBar": "The bar before",
    "player.position": "Where the music is",
    "player.bar": "Bar {bar}",
    "player.ofBars": "of {count} bars",
    "player.loopFrom": "From",
    "player.loopTo": "To",
    "player.slower": "Slower",
    "player.faster": "Faster",
    "player.background": "Background music",
    "player.backgroundUpload": "Upload an mp3",
    "player.backgroundNone": "No background music yet",
    "player.backgroundReplace": "Replace the background music",
    "player.backgroundRemove": "Remove the background music",
    "player.backgroundVolume": "The volume of the background music",
    "player.error": "The score could not be played",
    "lyrics.empty": "No lyrics yet",
    "lyrics.verse": "Verse {number}",
    "lyrics.bindNote": "Bind to a note",
    "lyrics.addVerse": "Add a verse",
    "lyrics.save": "Save the lyrics",
    "lyrics.hint": "Click a note in the score to write its syllable.",
    "correction.notes": "{count} notes, {low} below {threshold}",
    "correction.next": "Next to check",
    "correction.pick": "Pick a note in the picture to correct it",
    "correction.heading": "Recognition correction: page {page}, item {index}",
    "correction.summary": "{count} to confirm, the other {total} notes at {threshold}% or more",
    "correction.original": "The page, as it was read",
    "correction.page": "The page",
    "correction.noNotes": "No notes were found on this page.",
    "correction.uploaded": "The uploaded file",
    "correction.openFile": "Open {filename}",
    "correction.pdfHint": "The browser reads the PDF itself.",
    "correction.result": "The recognition result",
    "correction.items": "The items to confirm",
    "correction.detail": "The note {note}",
    "correction.detailWarning": "What the checker reported",
    "correction.detailBody": "Read as \u300c{degree}\u300d, {confidence}% confident.",
    "correction.accept": "Accept it",
    "correction.correct": "Correct the note",
    "correction.skip": "Skip",
    "correction.beatCount": "the beat count",
    "correction.nothing": "Nothing to confirm.",
    "correction.previous": "Previous",
    "correction.none": "Every note was recognised",
    "notes.pitch": "Pitch",
    "notes.octave": "Octave",
    "notes.duration": "Duration",
    "notes.dots": "Dots",
    "notes.save": "Save the note",
    "notes.delete": "Delete the note",
    "notes.pick": "Pick a note to edit it",
    "annotation.kind": "Kind",
    "annotation.text": "Text",
    "annotation.add": "Add",
    "annotation.cancel": "Cancel",
    "annotation.types.text": "Text",
    "annotation.types.highlight": "Highlight",
    "annotation.types.fingering": "Fingering",
    "annotation.types.dynamic": "Dynamic",
  },
  "zh-HK": {
    "app.title": "樂譜工作室",
    "app.export": "匯出",
    "app.loading": "載入中",
    "app.backToLibrary": "返回樂譜庫",
    "app.theme": "更換主題",
    "app.language": "更換語言",
    "app.lightTheme": "淺色主題",
    "app.darkTheme": "深色主題",
    "app.english": "English",
    "app.chinese": "繁體中文",
    "library.title": "樂譜庫",
    "library.subtitle": "你匯入過的每一份樂譜",
    "library.upload": "上傳樂譜",
    "library.uploading": "上傳中…",
    "library.empty": "還沒有任何樂譜",
    "library.emptyHint": "上載 PDF 或印刷樂譜的圖片，就可以開始了。",
    "library.error": "無法載入樂譜庫",
    "library.loading": "載入樂譜庫中",
    "library.scoreCount": "{count} 份樂譜",
    "library.notation.staff": "五線譜",
    "library.notation.numbered": "簡譜",
    "library.measures": "{count} 小節",
    "library.open": "開啟",
    "score.title": "樂譜",
    "score.notFound": "找不到這份樂譜",
    "score.loading": "載入樂譜中",
    "score.view.staff": "五線譜",
    "score.view.numbered": "簡譜",
    "score.view.both": "兩者並列",
    "score.view.label": "顯示哪一種記譜法",
    "score.annotate": "加註",
    "score.annotateStop": "停止加註",
    "score.draw": "手寫",
    "score.clearDrawings": "清除標記({count})",
    "score.drawStop": "停止手寫",
    "score.lyrics": "歌詞",
    "score.correction": "校正",
    "score.notes": "音符",
    "score.practice": "練習",
    "score.undo": "復原",
    "score.redo": "重做",
    "score.saving": "儲存中…",
    "score.saved": "已儲存",
    "score.empty": "這份樂譜是空的",
    "score.transpose": "移調",
    "score.transposeAmount": "{count} 個半音",
    "score.keySharpen": "調號升高",
    "score.keyFlatten": "調號降低",
    "score.instrument": "樂器",
    "score.instrumentAltoSax": "降E中音薩克斯",
    "score.instrumentGuitar": "結他",
    "score.instrumentFlute": "長笛",
    "score.instrumentPiano": "鋼琴",
    "score.sounding": "實際音高",
    "score.range": "是否適合這件樂器？",
    "score.rangeFits": "適合",
    "score.rangeDoesNotFit": "不適合 — 試試移調 {count} 個半音",
    "score.originalKey": "原調",
    "score.rename": "重新命名樂譜",
    "score.playingKey": "實際音高",
    "score.transposeReset": "還原",
    "score.transposeDown": "− 半音",
    "score.transposeUp": "+ 半音",
    "score.pickTargetKey": "直接選擇目標調",
    "score.instrumentFor": "為哪種樂器顯示",
    "score.instrumentHint": "以實際聽到的音高顯示。",
    "score.displayContent": "顯示內容",
    "score.chords": "和弦",
    "player.play": "播放",
    "player.stop": "停止",
    "player.tempo": "速度",
    "player.metronome": "節拍器",
    "player.countIn": "預備拍",
    "player.previousBar": "上一小節",
    "player.position": "播放位置",
    "player.bar": "第 {bar} 小節",
    "player.ofBars": "共 {count} 小節",
    "player.loop": "A-B 循環",
    "player.loopFrom": "由",
    "player.loopTo": "至",
    "player.slower": "慢一點",
    "player.faster": "快一點",
    "player.background": "背景音樂",
    "player.backgroundUpload": "上載 mp3",
    "player.backgroundNone": "尚未有背景音樂",
    "player.backgroundReplace": "更換背景音樂",
    "player.backgroundRemove": "移除背景音樂",
    "player.backgroundVolume": "背景音樂的音量",
    "player.error": "無法播放這份樂譜",
    "lyrics.empty": "還沒有歌詞",
    "lyrics.verse": "第 {number} 段",
    "lyrics.bindNote": "綁定到音符",
    "lyrics.addVerse": "新增一段",
    "lyrics.save": "儲存歌詞",
    "lyrics.hint": "點擊樂譜上的音符，就可以在下面寫字。",
    "correction.notes": "{count} 個音符，其中 {low} 個低於 {threshold}",
    "correction.next": "下一個",
    "correction.pick": "在圖片上點選要校正的音符",
    "correction.summary": "{count} to confirm, the other {total} notes at {threshold}% or more",
    "correction.original": "The page, as it was read",
    "correction.page": "頁面",
    "correction.noNotes": "這一頁沒有找到音符。",
    "correction.uploaded": "上傳的檔案",
    "correction.openFile": "開啟 {filename}",
    "correction.pdfHint": "PDF 由瀏覽器自己開啟。",
    "correction.result": "The recognition result",
    "correction.items": "The items to confirm",
    "correction.detail": "The note {note}",
    "correction.detailWarning": "What the checker reported",
    "correction.detailBody": "Read as \u300c{degree}\u300d, {confidence}% confident.",
    "correction.accept": "Accept it",
    "correction.correct": "Correct the note",
    "correction.skip": "Skip",
    "correction.beatCount": "the beat count",
    "correction.nothing": "Nothing to confirm.",
    "correction.previous": "Previous",
    "correction.none": "每個音符都認出來了",
    "notes.pitch": "音高",
    "notes.octave": "八度",
    "notes.duration": "時值",
    "notes.dots": "附點",
    "notes.save": "儲存音符",
    "notes.delete": "刪除音符",
    "notes.pick": "選一個音符來編輯",
    "annotation.kind": "類型",
    "annotation.text": "文字",
    "annotation.add": "加入",
    "annotation.cancel": "取消",
    "annotation.types.text": "文字",
    "annotation.types.highlight": "底色",
    "annotation.types.fingering": "指法",
    "annotation.types.dynamic": "力度",
  },
};

/** What the interface offers. */
export interface I18nValue {
  /** The language the chrome is in. */
  language: Language;
  /** Change the language. */
  setLanguage: (language: Language) => void;
  /** The chrome string for a key, with its placeholders filled in. */
  t: (key: string, values?: Record<string, string | number>) => string;
}

const I18nContext = createContext<I18nValue | null>(null);

/** The key of the language the browser asks for. */
function preferredLanguage(): Language {
  const wanted = typeof navigator === "undefined" ? "en" : navigator.language.toLowerCase();
  return wanted.startsWith("zh") ? "zh-HK" : "en";
}

/** Put the values into the placeholders of a message. */
function fill(message: string, values?: Record<string, string | number>): string {
  if (!values) {
    return message;
  }
  return message.replace(/\{(\w+)\}/g, (match, name: string) =>
    name in values ? String(values[name]) : match,
  );
}

/** The provider that holds the language. */
export function I18nProvider({ children }: { children: ReactNode }) {
  const [language, setLanguage] = useState<Language>(preferredLanguage);

  const t = useCallback(
    (key: string, values?: Record<string, string | number>) =>
      fill(MESSAGES[language][key] ?? MESSAGES.en[key] ?? key, values),
    [language],
  );

  const value = useMemo<I18nValue>(
    () => ({ language, setLanguage, t }),
    [language, t],
  );

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

/** The language and the translator. */
export function useI18n(): I18nValue {
  const value = useContext(I18nContext);
  if (!value) {
    throw new Error("useI18n must be used inside an I18nProvider");
  }
  return value;
}
