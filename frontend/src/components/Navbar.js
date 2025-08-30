import React from "react";
import { AppBar, Toolbar, Typography, IconButton } from "@mui/material";
import { Brightness4, Brightness7, PictureAsPdf } from "@mui/icons-material";

export default function Navbar({ darkMode, setDarkMode }) {
  return (
    <AppBar position="static" elevation={2}>
      <Toolbar>
        <PictureAsPdf sx={{ mr: 1 }} />
        <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: "bold" }}>
          PDF Q&A Assistant
        </Typography>
        <IconButton
          color="inherit"
          onClick={() => setDarkMode(!darkMode)}
        >
          {darkMode ? <Brightness7 /> : <Brightness4 />}
        </IconButton>
      </Toolbar>
    </AppBar>
  );
}
