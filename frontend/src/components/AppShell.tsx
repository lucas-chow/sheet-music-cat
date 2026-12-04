/**
 * The chrome around every page: the top bar and the content area.
 *
 * The bar holds the identity of the app, the way back to the library, and
 * the two switches that belong to the person rather than to the score — the
 * theme and the language.
 *
 * The way back is one way: to the library. Going back through the browser's
 * history would leave the app when the score was opened from a link.
 */

import { AppBar, Box, Button, IconButton, Stack, Toolbar, Tooltip, Typography } from "@mui/material";
import { useColorScheme } from "@mui/material/styles";
import type { ReactNode } from "react";
import { Link as RouterLink } from "react-router-dom";

import { useI18n } from "../contexts/I18nContext";
import { BackIcon, DownloadIcon, GlobeIcon, MoonIcon, MusicNoteIcon, SunIcon } from "./icons";

/** The languages the interface is offered in, in the order they cycle. */
const LANGUAGES = [
  { code: "en" as const, label: "English" },
  { code: "zh-HK" as const, label: "繁體中文" },
];

/**
 * The bar and the page.
 *
 * `title` and `subtitle` describe what is on screen; `onExport` adds the
 * export button.
 */
export function AppShell({
  title,
  subtitle,
  onExport,
  children,
}: {
  /** The page's own title, when the bar says something about it. */
  title?: string;
  subtitle?: string;
  /** The export button, when the page has something to export. */
  onExport?: () => void;
  children: ReactNode;
}) {
  const { t, language, setLanguage } = useI18n();
  const { mode, setMode } = useColorScheme();
  const isDark = mode === "dark";

  function nextLanguage() {
    const index = LANGUAGES.findIndex((entry) => entry.code === language);
    setLanguage(LANGUAGES[(index + 1) % LANGUAGES.length].code);
  }

  return (
    <Box sx={{ minHeight: "100dvh", display: "flex", flexDirection: "column" }}>
      <AppBar
        position="sticky"
        elevation={0}
        sx={{
          backgroundColor: "background.paper",
          color: "text.primary",
          borderBottom: 1,
          borderColor: "divider",
        }}
      >
        <Toolbar sx={{ gap: 1.5, minHeight: { xs: 56, sm: 64 } }}>
          <Tooltip title={t("app.backToLibrary")}>
            <IconButton
              component={RouterLink}
              to="/"
              aria-label={t("app.backToLibrary")}
              edge="start"
            >
              <BackIcon />
            </IconButton>
          </Tooltip>

          {/* The app's mark and name: the way home, and the one thing that
              is the same on every page. */}
          <Stack
            component={RouterLink}
            to="/"
            direction="row"
            spacing={0.75}
            sx={{ alignItems: "center", color: "inherit", textDecoration: "none" }}
          >
            <MusicNoteIcon sx={{ color: "secondary.main", fontSize: 22 }} />
            <Typography variant="subtitle2" sx={{ fontWeight: 600, whiteSpace: "nowrap" }}>
              {t("app.name")}
            </Typography>
          </Stack>

          {(title || subtitle) && (
            <Box sx={{ minWidth: 0, flexGrow: 1, ml: 1 }}>
              {title && (
                <Typography variant="body2" noWrap sx={{ fontWeight: 600 }}>
                  {title}
                </Typography>
              )}
              {subtitle && (
                <Typography variant="caption" color="text.secondary" noWrap>
                  {subtitle}
                </Typography>
              )}
            </Box>
          )}
          {!title && !subtitle && <Box sx={{ flexGrow: 1 }} />}

          {onExport && (
            <Button
              size="small"
              variant="outlined"
              color="inherit"
              startIcon={<DownloadIcon />}
              onClick={onExport}
              sx={{ mr: 1 }}
            >
              {t("app.export")}
            </Button>
          )}

          <Tooltip title={t("app.language")}>
            <IconButton aria-label={t("app.language")} onClick={nextLanguage}>
              <GlobeIcon />
            </IconButton>
          </Tooltip>

          <Tooltip title={isDark ? t("app.lightTheme") : t("app.darkTheme")}>
            <IconButton
              aria-label={isDark ? t("app.lightTheme") : t("app.darkTheme")}
              onClick={() => setMode(isDark ? "light" : "dark")}
            >
              {isDark ? <SunIcon /> : <MoonIcon />}
            </IconButton>
          </Tooltip>
        </Toolbar>
      </AppBar>

      <Box component="main" sx={{ flexGrow: 1, display: "flex", flexDirection: "column" }}>
        {children}
      </Box>
    </Box>
  );
}
