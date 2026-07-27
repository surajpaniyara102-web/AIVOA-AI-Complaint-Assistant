import { configureStore, createSlice } from '@reduxjs/toolkit';

// Redux Slice - Data save rakhne ke liye
const complaintSlice = createSlice({
  name: 'complaint',
  initialState: { data: null },
  reducers: {
    setComplaintData: (state, action) => {
      state.data = action.payload;
    }
  }
});

export const { setComplaintData } = complaintSlice.actions;

export const store = configureStore({
  reducer: {
    complaint: complaintSlice.reducer
  }
});