import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import api from "../api/api";

export const sendChatMessage = createAsyncThunk(
  "chat/send",
  async (message, { getState }) => {
    const { chat } = getState();
    const history = chat.messages.map((m) => ({ role: m.role, content: m.content }));
    const res = await api.post("/api/chat/", { message, session_id: "demo", history });
    return res.data;
  }
);

const chatSlice = createSlice({
  name: "chat",
  initialState: { messages: [], status: "idle", error: null },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: "user", content: action.payload });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.status = "loading";
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.messages.push({
          role: "assistant",
          content: action.payload.reply,
          toolCalls: action.payload.tool_calls,
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.error.message;
        state.messages.push({
          role: "assistant",
          content: "Sorry, something went wrong reaching the agent.",
        });
      });
  },
});

export const { addUserMessage } = chatSlice.actions;
export default chatSlice.reducer;
