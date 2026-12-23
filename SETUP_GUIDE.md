# Setup Guide (Roman Urdu): Colab + apna computer

Yeh guide us dost ke liye hai jo yeh project apne Google account aur apne computer par chalana chahta hai.
Do hisse hain:

1. **Google Colab:** dataset, training aur model (yahan GPU muft milta hai, computer par bojh nahi).
2. **Apna computer:** sirf website chalani hai (model browser mein chalta hai, Python ki zaroorat nahi).

---

## Hissa 1: Google Colab (model banana)

### Kya chahiye

- Ek Google account (Gmail).
- Google Drive mein kam az kam **3 GB khali jagah** (dataset zip ~0.5 GB, checkpoints, models, results).
- Chrome browser.

### Qadam ba qadam

1. **Notebook kholein:** <https://colab.research.google.com> par jayen, **File → Upload notebook** karein, aur
   `notebooks/Waste_Detection_and_Recycling.ipynb` chunein.
2. **GPU on karein:** **Runtime → Change runtime type → T4 GPU → Save**.
   (GPU ke baghair training din lagti hai; Section 14 khud rok dega.)
3. **Section 0 se 13 tak chalayen**, ek ek cell, **Shift + Enter** se. Har section ke end par "Verify"
   wali line parhein.
   - **Section 2 (Drive):** ek popup aayega: apna account chunein aur **Allow / Continue** dabayen.
     Jaldi karein: notebook sirf ~1 minute intezar karta hai. Agar `mount failed` likha aaye to cell dobara chalayen.
   - **Section 5 (download):** 3 GB, aam tor par 1–2 minute.
   - **Section 9 (preprocessing):** ~3 minute.
   - **Section 12:** tayyar dataset Drive par save hota hai, taa ke dobara download na karna pare.
4. **Section 14 (training):** isay chalayen aur intezar karein. T4 par andaazan **1–2 ghante**
   (early stopping jaldi bhi rok sakta hai). Tab khula rakhein.
5. **Section 15–17:** training graphs, **test set** par results (precision, recall, F1, mAP) aur sample tasveerein.
6. **Section 18:** model Drive par save hota hai aur website ke liye export hota hai:
   `MyDrive/Waste-Detection-and-Recycling/models/web/model.onnx` aur `model_info.json`.
7. **Section 19:** apni tasveer upload karein (19.1), phir 19.2 mein **Detect** dabayen. Confidence slider se
   kam ya zyada objects dekhein.
8. **Section 21:** teacher ke liye demo (test set ki 2 tasveerein).

### Agar Colab disconnect ho jaye

Kuch zaya nahi hota; sab Drive par hai. Dobara yeh chalayen:

1. Section 0, 1, 2, 3
2. Section 4 (Restore): dataset Drive se wapas aa jata hai
3. Section 13, phir Section 14: training **wahin se resume** hoti hai (`last.pt` se)

### Pehle se trained model ho to

Section 0–3 chalayen, phir Section 18.1 (helpers), phir **Section 20** mein `EXISTING_MODEL` mein `.pt` file
ka path likhein aur cell chalayen. Website ki files ban jayengi.

---

## Hissa 2: Apna computer (website chalana)

### Ek dafa install karein

1. **Node.js** (version **20.9 ya naya**, "LTS" wala): <https://nodejs.org> se download karke install karein.
   Check karne ke liye Command Prompt / PowerShell / Terminal mein likhein:
   ```
   node --version
   ```
   `v20.9.0` ya bara number aana chahiye.
2. Project ka poora folder (`Waste-Detection-and-Recycling`) apne computer par copy karein.

### Model website mein daalein

Google Drive se yeh **do files** download karein:

- `MyDrive/Waste-Detection-and-Recycling/models/web/model.onnx`
- `MyDrive/Waste-Detection-and-Recycling/models/web/model_info.json`

Phir dono ko is folder mein rakh dein: `Waste-Detection-and-Recycling/frontend/public/models/`

### Website chalayen

Terminal kholein, `frontend` folder mein jayen aur yeh chalayen:

```
cd Waste-Detection-and-Recycling/frontend
npm install
npm run dev
```

- `npm install` sirf pehli dafa (2–3 minute; internet chahiye).
- Phir browser mein kholein: <http://localhost:3000>
- **Choose photo** dabayen ya tasveer box mein drop karein. Boxes, har class ki ginti, aur har class ki
  reuse / upcycling / recycling recommendations nazar aayengi.
- Band karne ke liye terminal mein **Ctrl + C**.

### Masle aur hal

| Masla | Hal |
|---|---|
| Page par **"Model not found"** | `model.onnx` aur `model_info.json` dono `frontend/public/models/` mein hon, naam bilkul yehi hon. Page reload karein. |
| `npm` ya `node` "not recognized" | Node.js install karein, phir terminal band karke dobara kholein. |
| `npm install` mein error | Internet check karein; `node --version` 20.9+ ho. Phir `npm install` dobara. |
| Port 3000 busy | `npm run dev -- --port 3001` aur <http://localhost:3001> kholein. |
| Detection bohat slow | Chrome ya Edge istemal karein; doosre tabs band karein. Pehli detection thori slow hoti hai. |
| Koi object nahi mila | Confidence slider kam karein (e.g. 15%), ya saaf, qareeb se li gayi tasveer try karein. |

---

## Kaun si file kya hai

| File | Kaam |
|---|---|
| `notebooks/Waste_Detection_and_Recycling.ipynb` | Colab notebook (yahi upload karna hai) |
| `recommendation_engine/recommendations.json` | Har class ke reuse / upcycling / recycling options |
| `frontend/` | Website (Next.js) |
| `README.md` | Project ka English khulasa aur architecture |
