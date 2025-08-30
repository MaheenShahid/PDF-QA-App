import React, { useState } from "react";
import { Box, TextField, Button, Typography, Paper } from "@mui/material";

export default function QAChat({ chatHistory, handleAskQuestion }) {
  const [question, setQuestion] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (question.trim() === "") return;
    handleAskQuestion(question);
    setQuestion("");
  };

  return (
    <Box mt={4}>
      <Typography variant="h6" gutterBottom>
        ❓ Ask Questions about your PDF
      </Typography>

      {/* Chat Window */}
      <Box
        sx={{
          maxHeight: 400,
          overflowY: "auto",
          mb: 2,
          p: 2,
          borderRadius: "12px",
          backgroundColor: "background.paper",
          boxShadow: 2,
        }}
      >
        {chatHistory.length === 0 ? (
          <Typography variant="body2" color="text.secondary">
            No questions yet. Upload a PDF and start asking!
          </Typography>
        ) : (
          chatHistory.map((chat, idx) => (
            <Paper
              key={idx}
              sx={{
                p: 2,
                mb: 2,
                backgroundColor: "#395a8b", // light grey
                borderRadius: "16px",
              }}
            >
              <Typography variant="subtitle1" fontWeight="bold">
                ❓ {chat.question}
              </Typography>

              {chat.answers && chat.answers.length > 0 ? (
                chat.answers.map((ans, i) => (
                  <Box key={i} sx={{ ml: 2, mt: 1, p: 1 }}>
                    <Typography variant="body1">✅ {ans.answer}</Typography>

                    {/* 🟢 Score show karein */}
                    {ans.score !== undefined && (
                      <Typography
                        variant="caption"
                        sx={{ color: "lightgreen", display: "block" }}
                      >
                        🔹 Score: {(ans.score * 100).toFixed(2)}%
                      </Typography>
                    )}

                    {ans.page && (
                      <Typography variant="caption" color="text.secondary">
                        📄 Page: {ans.page}
                      </Typography>
                    )}
                    {ans.context && (
                      <Typography
                        variant="body2"
                        color="text.secondary"
                        sx={{ mt: 1 }}
                      >
                        <b>Context:</b> {ans.context}
                      </Typography>
                    )}
                  </Box>
                ))
              ) : (
                <Typography color="error">⚠️ No answers found</Typography>
              )}
            </Paper>
          ))
        )}
      </Box>

      {/* Input */}
      <form onSubmit={handleSubmit} style={{ display: "flex", gap: "10px" }}>
        <TextField
          fullWidth
          variant="outlined"
          placeholder="Type your question..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <Button type="submit" variant="contained">
          Ask
        </Button>
      </form>
    </Box>
  );
}
