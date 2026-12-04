/**
 * The icon set: Font Awesome's solid icons.
 *
 * The paths come from `@fortawesome/free-solid-svg-icons`, which is bundled
 * into the build — no icon font and no network request at run time
 * (DEV-UI-19). Each icon is drawn by MUI's `SvgIcon`, so it takes `color`,
 * `fontSize` and `sx` like every other component in the interface.
 */

import { SvgIcon } from "@mui/material";
import type { SvgIconProps } from "@mui/material";
import {
  faArrowRightArrowLeft,
  faBackwardStep,
  faChevronLeft,
  faChevronRight,
  faDownload,
  faGlobe,
  faHandPointer,
  faHighlighter,
  faListOl,
  faMoon,
  faMusic,
  faPen,
  faPencil,
  faPlay,
  faSliders,
  faStop,
  faSun,
  faTableColumns,
  faUpload,
  faVolumeHigh,
} from "@fortawesome/free-solid-svg-icons";

/** The props every icon takes. */
export type IconProps = SvgIconProps;

/**
 * The parts of a Font Awesome icon that are drawn.
 *
 * The tuple is the view box width, the view box height, the ligatures, the
 * unicode point and the path data.
 */
type FontAwesomeIcon = {
  icon: [number, number, string[], string, string | string[]];
};

/**
 * Build an icon component from a Font Awesome definition.
 *
 * The view box of an icon is not always square — the chevron is taller than
 * it is wide — so it is read from the definition rather than assumed. An
 * icon made of several paths is drawn as several paths.
 */
function fontAwesome(icon: FontAwesomeIcon, name: string) {
  const [width, height, , , path] = icon.icon;
  const paths = Array.isArray(path) ? path : [path];
  const Component = (props: IconProps) => (
    <SvgIcon {...props} viewBox={`0 0 ${width} ${height}`}>
      {paths.map((data) => (
        <path d={data} key={data.slice(0, 32)} />
      ))}
    </SvgIcon>
  );
  Component.displayName = `${name}Icon`;
  return Component;
}

/** The app's mark and the score's symbol. */
export const MusicNoteIcon = fontAwesome(faMusic, "MusicNote");

/** The numbered notation — a list of numbers. */
export const NumberedIcon = fontAwesome(faListOl, "Numbered");

/** The two notations side by side. */
export const SideBySideIcon = fontAwesome(faTableColumns, "SideBySide");

/** Play. */
export const PlayIcon = fontAwesome(faPlay, "Play");

/** Stop. */
export const StopIcon = fontAwesome(faStop, "Stop");

/** The A-B loop. */
export const LoopIcon = fontAwesome(faArrowRightArrowLeft, "Loop");

/** Upload a file. */
export const UploadIcon = fontAwesome(faUpload, "Upload");

/** Download an export. */
export const DownloadIcon = fontAwesome(faDownload, "Download");

/** The sun — the light theme. */
export const SunIcon = fontAwesome(faSun, "Sun");

/** The moon — the dark theme. */
export const MoonIcon = fontAwesome(faMoon, "Moon");

/** The globe — the language. */
export const GlobeIcon = fontAwesome(faGlobe, "Globe");

/** A pencil — annotate the notes. */
export const AnnotateIcon = fontAwesome(faPencil, "Annotate");

/** A brush — draw on the score. */
export const DrawIcon = fontAwesome(faPen, "Draw");

/** A highlighter — mark a passage. */
export const HighlightIcon = fontAwesome(faHighlighter, "Highlight");

/** A finger — the fingering. */
export const FingeringIcon = fontAwesome(faHandPointer, "Fingering");

/** The metronome. */
export const MetronomeIcon = fontAwesome(faSliders, "Metronome");

/** A speaker — the volume. */
export const VolumeIcon = fontAwesome(faVolumeHigh, "Volume");

/** A chevron to the left — go back. */
export const BackIcon = fontAwesome(faChevronLeft, "Back");

/** A chevron to the right — go forward. */
export const ForwardIcon = fontAwesome(faChevronRight, "Forward");

/** Skip back — the bar before this one. */
export const PreviousBarIcon = fontAwesome(faBackwardStep, "PreviousBar");
