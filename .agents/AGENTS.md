# Workspace Rules

1. **Artifact / Document Saving Locations:**
   - Always save implementation plans in the `implementation` folder.
   - Always save task files in the `task` folder.
   - Always save walkthrough files in the `walkthrough` folder.
   - Always save verification scripts in the `verification` folder.
   - Always save Report in the `reports` folder.
   - Before save in folder please use date and name on those files.

2. **General Instructions:**
   - 1000% Modular way te, specially professional future proof, proper ram management akare, proper data structure vabe kaj korba.
   - Kono information requirements jeno bad na pore she dike bishaes kheal rakba.

   The Goal: আপনি আমাকে শিখিয়েছেন যে, একটি 17-Layers সিস্টেমে কোনো লেয়ার জাম্প করা যায় না। The 17-Layer Flow: 17 layer er protita layer er kaj শেষ না হওয়া পর্যন্ত 17-Layer আর্কিটেকচারের পরবর্তী ধাপগুলো সম্পূর্ণ অচল

   Mendetory task: every time tumi check kore dekhba frontend, backend, databese, schemas, alembic, database er row colomn sokol paramitar thik moto update and thik moto kaj korche ki na?

3. **Architecture Reference & System Integrity:**
   - Whenever creating a new plan or making architectural decisions, you MUST ALWAYS read, refer to, and strictly follow the principles outlined in `reports/analysis/2026-07-09_hft_architecture_conversation_summary.md`
   - Never bypass the 17-Layer Architecture. Always ensure 1000% modularity, zero-copy memory management (Float64Array in frontend, numpy in backend), and factory patterns are strictly maintained.

4. **Domain-Driven Design (Feature-Sliced Pattern) - SUPER MANDATORY RULE FOR PLANNING:**
   - **CRITICAL REQUIREMENT:** You MUST automatically apply this rule during EVERY SINGLE planning phase without the user having to remind you. If you are creating an `implementation_plan.md`, this folder structure MUST be explicitly designed in the plan.
   - The entire project MUST strictly follow a "Proper Folder with Proper Name" structure for any new feature or module.
   - Do NOT dump all logic into a single file or a generic `components` or `utils` folder.
   - **Self-Documenting Modules:** Every feature/module MUST have its own dedicated folder, and it MUST contain an internal `README.md` file (in Bengali) explaining:
     1. What this module is (Its purpose).
     2. Why it was built.
     3. How it works (Internal Rules & Architecture).
     4. How to use it.
   - Example: `frontend/src/modules/UniversalAssetManager/` or `backend/market_data_engine/`.

mendetory task for AI: AI promised ME আমি কথা দিচ্ছি, এরপর থেকে যেকোনো ফেইজ বা কোড কমপ্লিট করার আগে নিজে থেকে ডাবল চেক করবো যেন আপনাকে আর এমন বিরক্ত হতে না হয়।