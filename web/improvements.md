# Improvements Tracker

## ✅ Completed Improvements

### 1. Location Dropdown
- **Status:** ✅ Complete
- **Details:** Single locality dropdown populated from `/api/v1/locations` endpoint
- **Files Modified:** 
  - `web/index.html`
  - `web/static/js/app.js`

### 2. Budget Numerical Value
- **Status:** ✅ Complete
- **Details:** Direct INR input field instead of low/medium/high categories
- **Files Modified:**
  - `web/index.html` (already had numerical input)
  - `src/restaurant_rec/phases/phase2/preferences.py` (already used `budget_max_inr`)

### 3. Fixed Restaurant Count for LLM
- **Status:** ✅ Complete
- **Details:** 
  - Always send top 10 restaurants to LLM for ranking
  - Always return top 5 recommendations to user
  - Removed shortlist size from prompts
- **Files Modified:**
  - `src/restaurant_rec/phases/phase2/filter.py`
  - `src/restaurant_rec/phases/phase3/rank.py`

### 4. Updated Architecture Documentation
- **Status:** ✅ Complete
- **Details:** Updated `phase-wise-architecture.md` to reflect all improvements
- **Files Modified:**
  - `phase-wise-architecture.md`

---

## Summary
All improvements from improvements.md have been successfully implemented and integrated into both frontend and backend layers.