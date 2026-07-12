import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import api from "../api/api";

export const fetchInteractions = createAsyncThunk("interactions/fetchAll", async () => {
  const res = await api.get("/api/interactions/");
  return res.data;
});

export const fetchInteractionById = createAsyncThunk(
  "interactions/fetchOne",
  async (id) => {
    const res = await api.get(`/api/interactions/${id}`);
    return res.data;
  }
);

export const createInteraction = createAsyncThunk(
  "interactions/create",
  async (payload) => {
    await api.post("/api/interactions/", payload);
    const res = await api.get("/api/interactions/");
    return res.data;
  }
);

export const updateInteraction = createAsyncThunk(
  "interactions/update",
  async ({ id, updates }) => {
    await api.patch(`/api/interactions/${id}`, updates);
    const res = await api.get("/api/interactions/");
    return res.data;
  }
);

const interactionsSlice = createSlice({
  name: "interactions",
  initialState: { items: [], activeInteraction: null, status: "idle", error: null },
  reducers: {
    clearActiveInteraction: (state) => {
      state.activeInteraction = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.status = "loading";
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.items = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.error.message;
      })
      .addCase(fetchInteractionById.fulfilled, (state, action) => {
        state.activeInteraction = action.payload;
      })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.items = action.payload;
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        state.items = action.payload;
      });
  },
});

export const { clearActiveInteraction } = interactionsSlice.actions;
export default interactionsSlice.reducer;
