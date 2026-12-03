import { createTheme } from "@mui/material/styles";

/**
 * The design tokens.
 *
 * Every colour, space and type size in the interface comes from here
 * (DEV-UI-01) — no component hard-codes a value. The two schemes share
 * their hues so a score looks like the same object in either light.
 *
 * The ink-and-paper palette is the identity of the tool: a warm paper ground,
 * a slate-blue ink, and a bronze accent that reads as a brass instrument.
 */
export const theme = createTheme({
  // The schemes change when the user asks for them, not when the operating
  // system does — without the class selector the theme follows the OS and the
  // toggle in the bar does nothing.
  cssVariables: { colorSchemeSelector: "class" },
  colorSchemes: {
    light: {
      palette: {
        primary: { main: "#2f4858", light: "#4a6b80", dark: "#1d303b" },
        secondary: { main: "#8a6d3b", light: "#ab8a52", dark: "#634d28" },
        background: { default: "#f7f4ee", paper: "#fffdf9" },
        text: { primary: "#1f2a31", secondary: "#5b6871" },
        divider: "rgba(31, 42, 49, 0.14)",
        success: { main: "#3f7d52" },
        warning: { main: "#a8730f" },
        error: { main: "#b3402f" },
        info: { main: "#37618f" },
      },
    },
    dark: {
      palette: {
        primary: { main: "#8fb3cf", light: "#b6d0e4", dark: "#5d87a6" },
        secondary: { main: "#c9a765", light: "#dcbd87", dark: "#96793f" },
        background: { default: "#14181c", paper: "#1c2126" },
        text: { primary: "#e8eaed", secondary: "#9fabb4" },
        divider: "rgba(232, 234, 237, 0.16)",
        success: { main: "#7fc496" },
        warning: { main: "#e0b155" },
        error: { main: "#ef8a75" },
        info: { main: "#8fb8e0" },
      },
    },
  },
  defaultColorScheme: "light",
  typography: {
    fontFamily:
      '"Iowan Old Style", "Palatino Linotype", Palatino, Georgia, "Songti SC", serif',
    h1: { fontSize: "2.25rem", fontWeight: 600, letterSpacing: "-0.01em" },
    h2: { fontSize: "1.75rem", fontWeight: 600, letterSpacing: "-0.01em" },
    h3: { fontSize: "1.375rem", fontWeight: 600 },
    h4: { fontSize: "1.125rem", fontWeight: 600 },
    h5: { fontSize: "1rem", fontWeight: 600 },
    h6: { fontSize: "0.9375rem", fontWeight: 600 },
    subtitle1: { fontSize: "0.9375rem" },
    subtitle2: { fontSize: "0.875rem" },
    body1: { fontSize: "0.9375rem" },
    body2: { fontSize: "0.8125rem" },
    button: { fontSize: "0.8125rem", fontWeight: 600, textTransform: "none" },
    caption: { fontSize: "0.75rem", letterSpacing: "0.02em" },
    overline: { fontSize: "0.6875rem", letterSpacing: "0.12em", fontWeight: 600 },
  },
  shape: { borderRadius: 10 },
  spacing: 8,
  components: {
    MuiButton: {
      defaultProps: { disableElevation: true },
      styleOverrides: {
        root: { borderRadius: 8, paddingInline: 14 },
        sizeSmall: { paddingInline: 10, minHeight: 32 },
      },
    },
    MuiIconButton: {
      styleOverrides: {
        root: { borderRadius: 8 },
        sizeSmall: { padding: 5 },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: { backgroundImage: "none" },
      },
    },
    MuiCard: {
      defaultProps: { variant: "outlined" },
      styleOverrides: {
        root: {
          borderRadius: 12,
          transition: "border-color 140ms ease, box-shadow 140ms ease, transform 140ms ease",
        },
      },
    },
    MuiToggleButton: {
      styleOverrides: {
        root: {
          textTransform: "none",
          fontWeight: 600,
          borderColor: "var(--mui-palette-divider)",
          // The default grey is too light on the paper ground to pass the
          // contrast rule, so the unselected button takes the ink colour.
          color: "var(--mui-palette-text-primary)",
          "&.Mui-selected": {
            color: "var(--mui-palette-primary-contrastText)",
            backgroundColor: "var(--mui-palette-primary-main)",
          },
          "&.Mui-selected:hover": {
            backgroundColor: "var(--mui-palette-primary-main)",
          },
        },
      },
    },
    MuiTab: {
      styleOverrides: {
        root: { textTransform: "none", fontWeight: 600, minHeight: 44 },
      },
    },
    MuiTooltip: {
      defaultProps: { arrow: true },
    },
    MuiChip: {
      styleOverrides: {
        root: { fontWeight: 600 },
      },
    },
    MuiTextField: {
      defaultProps: { size: "small" },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: { borderRadius: 8 },
      },
    },
  },
});
