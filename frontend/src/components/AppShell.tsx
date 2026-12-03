/**
 * The chrome around every page: the top bar and the content area.
 *
 * The bar holds the identity of the app, the way back to the library, and
 * the two switches that belong to the person rather than to the score — the
 * theme and the language.
 */

import { AppBar, Box, Button, IconButton, Toolbar, Tooltip, Typography } from "@mui/material";
import { useColorScheme } from "@mui/material/styles";
import type { ReactNode } from "react";
import { Link as RouterLink } from "react-router-dom";

import { useI18n } from "../contexts/I18nContext";
import { BackIcon, DownloadIcon, GlobeIcon, MoonIcon, SunIcon } from "./icons";

/** The languages the interface is offered in, in the order they cycle. */
const LANGUAGES = [
  { code: "en" as const, label: "English" },
  { code: "zh-HK" as const, label: "繁體中文" },
];

/**
 * The bar and the page.
 *
 * `title` and `subtitle` describe what is on screen; `onBack` adds the way
 * back to the library.
 */
export function AppShell({
  title,
  subtitle,
  onBack,
  onExport,
  children,
}: {
  title: string;
  subtitle?: string;
  onBack?: () => void;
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
          {onBack && (
            <Tooltip title={t("app.backToLibrary")}>
              <IconButton
                component={RouterLink}
                to="/"
                onClick={onBack}
                aria-label={t("app.backToLibrary")}
                edge="start"
              >
                <BackIcon />
              </IconButton>
            </Tooltip>
          )}

          <Box sx={{ minWidth: 0, flexGrow: 1 }}>
            <Typography
              variant="h6"
              component="h1"
              noWrap
              sx={{ fontWeight: 600, lineHeight: 1.2 }}
            >
              {title}
            </Typography>
            {subtitle && (
              <Typography variant="body2" color="text.secondary" noWrap>
                {subtitle}
              </Typography>
            )}
          </Box>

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
