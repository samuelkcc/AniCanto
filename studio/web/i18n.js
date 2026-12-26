import {sourceModesTranslation} from './source-modes-copy.js';
import {preparationTranslation} from './source-preparation-copy.js';
import {editorLocale} from './editor-locale.js';
import {reviewLocale} from './review-locale.js';
import {localeData} from './locale-data.js';
import {storageTranslation} from './storage-copy.js';
const zh={
"Pause and save before switching videos.":"請先暫停並儲存，然後切換影片。",
"Retained source audio":"保留原聲",
"Shared subtitle continuation":"共用字幕延續片段",
"No assigned subtitle wording":"未有配對字幕文字",
"Source retention does not certify target dubbing or complete meaning coverage.":"保留原聲唔代表已交付目標配音，亦唔代表意思已完整涵蓋。",
"Open dialogue":"查看對白",

"Automatic: subtitles first when readable text subtitles are available; otherwise speech first with OCR assistance. Expert mode can select a manual workflow. Saved jobs keep their source choice.":"自動：有可讀文字字幕時以字幕為主；否則以語音為主、OCR 輔助。專家模式可手動選流程；已保存工作維持原選擇。",
"Generation input error":"生成輸入錯誤",
"Target voice skipped for uncertain timing":"對時未確認而跳過目標配音",
"source audio retained":"段保留原聲",

"Global":"全域",
"AI repair":"AI 修復",
"Individual settings":"個別設定",
"Only this video. Changes are saved separately.":"只套用目前影片，改動會獨立儲存。",
"Applies to videos using global settings. Saved running and paused jobs keep their settings.":"套用至沿用全域設定嘅影片；已開始或暫停工作保留已儲存設定。",
"Install this voice model in Model hub before using individual settings.":"請先喺模型中心安裝呢個配音模型，再用個別設定選擇。",
"Full AI review also analyzes character frames on desktop.":"桌面版完整 AI 覆核亦會分析角色畫面。",
"Limit dubbing to original speech duration":"限制配音至原聲時長",
"Off: keep natural-length dubbing and allow dialogue overlap. On: measure after silent-edge removal; shorten and record an overlong line once. Original subtitles stay unchanged.":"關閉：保留自然長度，容許配音跨入下一句重疊。開啟：扣除可確認首尾靜音後量度，真正超時先縮稿重配一次。原裝字幕不變。",
"Record once. Optional switches add review, repair and duration control.":"先生成一條錄音；可分別開啟覆核、自動修復同時長限制。",
"Restart / update dubbing":"重新製作／更新配音",
"Restart this video without removing it from the list. Earlier movies, recordings and saved work are kept.":"唔使移除影片再加入；舊成品、錄音同已保存工作會保留。",
"Restart conversion":"重新開始轉換",
"Run source recognition, subtitles, translation and dubbing again with the current production settings.":"按目前製作設定，重新辨識原聲、處理字幕、翻譯及配音。",
"Regenerate voices only":"只重新生成配音",
"Keep the existing dialogue, translations and timing. Generate new recordings for the current audio tracks, then export a new version.":"保留現有對白、翻譯及時間；重新生成目前聲道嘅錄音，再輸出新版本。",
"Add a voice track":"新增配音聲道",
"Choose a language and voice engine. Missing target-language text is prepared for the new track; existing tracks stay unchanged.":"選擇語言及配音引擎；新語言欠缺嘅稿件會先補齊，原有聲道會保留。",
"Voice updates become available after this video has a translated draft.":"影片有翻譯稿後，就可以更新配音或新增聲道。",
"The selected video changed. Open the update menu again.":"選取嘅影片已改變，請重新開啟更新選單。",

"Workflow notices":"流程提示",
"Check the workflow notices above":"請檢查上方流程提示",

"OCR needs attention":"OCR 需要檢查",
"Some screen subtitles could not be read. Audio transcription was used; existing recordings are retained.":"部分畫面字幕未能辨識，已按原聲聽寫處理；現有錄音已保留。",
"Original performances and songs retained":"已保留原聲表演及歌曲",

"Full Drama 3":"完整 Drama 3",
"Can try · memory pressure":"可嘗試・記憶體壓力",
"Apple Silicon: 32 GB unified memory can try full Drama 3 with Qwen 9B; 64 GB is recommended for the tested Drama 3 + Qwen 35B setup.":"Apple Silicon：32 GB 統一記憶體可嘗試完整 Drama 3 配 Qwen 9B；實測 Drama 3 配 Qwen 35B 建議使用 64 GB。",
"Windows: full Drama 3 Q2 runs on CPU and needs about 22 GB system RAM; 32 GB RAM or more is recommended. Dedicated VRAM does not accelerate this Drama 3 build.":"Windows：完整 Drama 3 Q2 用 CPU，預估需要約 22 GB 系統 RAM；建議 32 GB RAM 或以上。獨立顯示卡 VRAM 唔會加速呢個 Drama 3 版本。",
"Reserve at least 8 GB system memory for the operating system. On a 32 GB Mac, the 28 GB Drama 3 estimate exceeds the remaining 24 GB model budget.":"至少預留 8 GB 系統記憶體畀作業系統。32 GB Mac 扣除預留後，模型預算係 24 GB；Drama 3 預估 28 GB，會超出預算。",
"Memory pressure: loading may use swap and become very slow.":"記憶體壓力：載入可能使用交換空間，速度會大幅下降。",
"System-memory models reserve at least 8 GB RAM. You may choose a model above the advised budget; loading may use swap, become very slow or fail.":"系統記憶體模型會預留最少 8 GB RAM。你仍可選用超出建議預算嘅模型，但載入可能使用交換空間、嚴重變慢或失敗。",
"At least 8 GB RAM is reserved for the operating system.":"至少預留 8 GB RAM 畀作業系統。",
"This selection exceeds the advised model budget. You can try to load it, but swap, severe slowdown or failure is possible.":"所選模型超出建議記憶體預算。仍可嘗試載入，但可能使用交換空間、嚴重變慢或失敗。",
"First audible take retained":"已保留首次有聲錄音",
"Edit / retake":"編輯／重錄",
"Retake this line":"重錄呢一句",
"Voice for this line":"呢句使用嘅聲音",
"Save selected voice":"儲存所選聲音",
"Keep the first audible take; repair missing speech only":"保留首次有聲錄音；只補真正冇聲嘅對白",
"Language concerns are shown in the review report without replacing audible recordings.":"語言疑點會列入校對報告，但唔會取代有聲錄音。",
"Automatically try another installed voice model for missing lines":"缺聲時自動試用其他已安裝配音模型",
"Only verified target-language recordings replace missing speech.":"只有通過核對嘅目標語言錄音先會補上缺聲對白。",
"This recording uses a bundled Cantonese / English voice, not the original character voice. Language repair does not confirm voice similarity.":"呢段採用內置廣東話／英文後備聲線，並非原角色聲線；補回語言唔代表已成功模擬聲線。",
"Processing environment":"處理環境",
"Preparing components…":"正在準備元件…",
"Your assistant is preparing the studio":"主題助手正在準備工作室",
"Preparing your studio…":"正在準備工作室…",
"Loading your projects…":"正在載入專案…",
"Preparing your projects…":"正在整理專案…",
"Installing components…":"正在安裝元件…",
"Downloading model files…":"正在下載模型…",
"Opening workspace…":"正在進入工作室…",
"Loading project…":"正在載入項目…",
"Preparing preview…":"正在準備預覽…",
"Setup needs attention":"部署需要跟進",
"Installation details":"安裝詳情",
"Follow latest":"跟隨最新記錄",
"Copy details":"複製詳情",
"Copied":"已複製",
"Models downloading / preparing":"模型下載及準備中",
"Automatic download":"自動下載",
"Downloading":"下載中",
"Setup failed":"部署失敗",
"Setup failed · view details":"部署失敗・查看詳情",
"Selected voice model":"目前選用配音模型",
"Downloaded and ready":"已下載，可以使用。",
"Download in progress":"正在下載，完成前暫時未能使用。",
"Setup failed; this model is not ready.":"部署失敗，呢個模型暫時未能使用。",
"Selected, but not downloaded yet.":"已選用，但尚未下載完成。",
"Retry setup":"重新部署",
"View error details":"查看錯誤詳情",
"Downloaded":"已下載",
"Cantonese only":"只支援廣東話",
"Wait for the current task to finish before changing models.":"請等目前工作完成後再更換模型。",
"WenetSpeech-Yue supports Cantonese only. Choose another engine for English or bilingual dubbing.":"WenetSpeech-Yue 只支援廣東話；英文或雙語配音請揀其他模型。",
"This voice model is not available for this computer.":"呢部電腦暫時未能使用呢個語音模型。",
"Visual role analysis (about 3× processing time)":"影像輔助角色分析（約需 3 倍處理時間）",
"Analyses frames and portraits. Allow about three times the processing time of Normal mode.":"分析畫面同角色頭像，處理時間約為一般模式嘅 3 倍。",

"Checking downloaded files…":"正在掃描下載檔案…",
"Removing downloaded files…":"正在移除下載檔案…",
"Removal progress":"移除進度",
"Removal complete":"移除完成",
"Some files could not be removed":"部分檔案未能移除",
"Projects, source videos and finished exports were kept.":"專案、原片同輸出成品已保留。",
"Setup is ready to use again without restarting the app.":"唔使重開 App，可以立即重新部署。",
"Removal finished; setup status needs refreshing":"移除已完成，需要重新整理部署狀態",
"Refresh setup":"重新整理部署",
"The app will close so Windows can remove files in use. Open it again to set up models.":"App 會先關閉，等 Windows 移除使用中嘅檔案；重新開啟後即可部署模型。",
"Setup did not finish":"部署未完成",
"The local runtime could not start. Retry setup to repair it.":"本機執行環境啟動唔到，請重新部署以修復。",
"Retry setup to continue. Existing verified downloads are kept.":"請重新部署以繼續，已校驗嘅下載會保留。",
"Error details":"錯誤詳情",

"GitHub project":"GitHub 專案",
"Text translation models":"文字翻譯模型",
"Drama 3 + Qwen 35B gave the best Cantonese listening results so far; other combinations may retain a Japanese accent.":"Drama 3 + Qwen 35B 嘅廣東話試聽效果最佳；其他組合可能帶日語口音。",
"Drama 3 sounds closer to Hong Kong Cantonese in our listening tests. Other models may retain a Japanese accent.":"Drama 3 嘅試聽效果較接近香港廣東話；其他模型可能帶日語口音。",
"Closer to a Hong Kong Cantonese accent":"較接近香港廣東話口音",
"May retain a Japanese accent":"可能帶日語口音",
"Hardware details":"硬件詳情",
"Models & storage":"模型與儲存空間",
"Downloaded models":"已下載模型",
"No downloaded models":"未有已下載模型",
"Runtime cleanup":"清除執行環境",
"Remove downloaded models and their execution environments for a fresh setup.":"清除模型及執行環境，方便重新部署。",
"Drag to reorder":"拖動排序",
"Move up":"上移",
"Move down":"下移",
"Video order saved":"影片次序已保存",
"Order changed. The current video continues; waiting videos follow the new order.":"次序已更新。正在處理嘅影片會繼續，其餘按新次序處理。",
"The video list changed. Try moving the video again.":"影片清單有變，請重新移動影片。",
"Drag the handle or use the arrows to change processing order.":"拖動把手或用箭嘴調整處理次序。",

"Used in preview; verification pending":"預覽使用中；仍待核對",
"Target-language voice fallback":"目標語言後備聲線",
"Try a target-language voice reference":"試用目標語言聲線參考",
"A bundled target-language reference was tried with the same engine. The voice may differ from the original character.":"已用同一引擎試讀內置目標語言參考，聲線可能同原角色有差異。",
"Original voice retained in preview":"預覽保留原聲",
"This incomplete preview retains the original speech for this line. Translation is still unresolved.":"呢份未完整預覽保留咗本句原聲，翻譯配音仍未完成。",

"Memory saving":"省記憶體",
"(Closer to a Hong Kong Cantonese accent)":"（較接近香港廣東話口音）",
"(May retain a Japanese accent)":"（可能帶日語口音）",

"Original speech length":"原聲發聲長度",
"Voice reference length":"聲線參考長度",
"Generated recording length":"生成錄音長度",
"Available speaking time":"可用配音時段",
"Excess duration":"超出時長",
"Source dialogue":"原裝對白",
"Translated script":"翻譯稿",
"Heard in generated recording":"生成錄音辨識結果",
"Not measured yet":"未有量度結果",
"Not available yet":"暫未提供",
"seconds":"秒",
"Listen to original mix":"試聽原裝混音",
"Listen to separated voice":"試聽分離聲音",
"Listen to generated recording":"試聽生成錄音",
"Unavailable audio sources are disabled. Listening does not adopt a recording.":"未有檔案嘅試聽按鈕會停用；試聽唔會採用錄音。",
"Remove silent edges":"移除首尾靜音",
"Shorten while preserving meaning":"保留意思精簡台詞",
"Regenerate complete dialogue":"重新生成完整對白",
"Condition the source reference":"重新處理原聲參考",
"Keep the best available take":"保留目前最佳錄音",
"Selected; check timing separately":"已選用；時長另外核對",
"Recovered saved recording":"已恢復儲存錄音",
"Not verified":"未通過核對",
"Generation failed":"生成失敗",
"Meaning not verified":"未能確認意思相符",
"Queued":"等待處理",
"Generating":"生成中",
"Awaiting verification":"等待核對",
"Not applicable":"不適用",
"Finish translation, then generate and check affected lines.":"先完成缺少翻譯，再生成並核對受影響對白。",
"Automatic repair and rechecking are still running.":"自動修復同重新核對仍然進行中。",
"Automatic attempts finished. Compare the retained recordings and saved output.":"自動嘗試已完成，可比較保留錄音同已儲存輸出。",
"Text model memory release could not be confirmed. Saved recordings are retained; the next large model was not loaded.":"未能確認文字模型已釋放記憶體；已保留錄音，未載入下一個大模型。",

"CosyVoice 3 supports Apple Silicon Mac with PyTorch CPU or Windows with NVIDIA CUDA. Choose a compatible voice engine.":"CosyVoice 3 可喺 Apple Silicon Mac 使用 PyTorch CPU，或喺配備 NVIDIA 顯示卡及可用 CUDA 環境嘅 Windows 使用；請選相容配音引擎。",
"cosyvoice3-requires-windows-nvidia":"CosyVoice 3 可喺 Apple Silicon Mac 使用 CPU，或喺 Windows NVIDIA 使用 CUDA；請選相容配音引擎。",

"Highest quality (closer to a Hong Kong Cantonese accent)":"最高品質（較接近香港廣東話口音）",
"Balanced (may retain a Japanese accent)":"平衡（可能帶日語口音）",
"Memory saving (may retain a Japanese accent)":"省記憶體（可能帶日語口音）",

"Scroll timeline left":"向左瀏覽時間線",
"Scroll timeline right":"向右瀏覽時間線",
"Show playhead":"移到播放位置",
"Browse timeline":"左右瀏覽時間線",
"Drag the ruler to browse the timeline":"拖住時間尺可左右瀏覽時間線",

"Supporting models":"其他處理模型",
"Model weight notices":"模型權重授權",
"Processing runtimes":"處理環境",
"Artwork, fonts and references":"插畫、字體與參考錄音",
"Native tools and application libraries":"原生工具與程式庫",

 "When imitating a character from Japanese reference audio, some speech models may produce Cantonese with an accent. In this project’s listening tests so far, Drama 3 has sounded closer to the everyday Cantonese familiar to Hong Kong listeners. Results still depend on the reference recording, character voice and source material.":"以日文原聲模擬角色聲線時，部分語音模型生成嘅廣東話可能帶有口音。本項目目前嘅試聽測試中，Drama 3 嘅發音較接近香港人日常聽慣嘅廣東話。實際效果仍會受參考錄音、角色聲線及影片內容影響。",
 "Shared files retained for other models":"其他模型仍需使用嘅共用檔案已保留",
 "Unverified":"未確認",
 "Pause processing before removing a model.":"請先暫停並保存正在進行嘅工作，再移除模型。",
 "Pause processing before checking another source language.":"請先暫停並保存正在進行嘅工作，再檢查另一條影片嘅語言。",
 "Pause processing before clearing cache.":"請先暫停並保存正在進行嘅工作，再清理暫存。",
 "Pause conversion before repairing models.":"請先暫停並保存轉換，再修復模型。",
 "The task ended, but its queue status could not be saved. Reopen the app to recover saved work. See Terminal for details.":"工作已停止，但未能儲存清單狀態。請重新開啟 App 恢復已儲存工作；詳情可喺終端機查看。",

 "Why this is a preview":"點解呢個係預覽？",
 "Automatic repair reached its limit for these lines. The playable preview, original audio and successful recordings are retained.":"以下對白已達自動修復上限；可觀看預覽、原聲同成功錄音已保留。",
 "This preview is not marked as a complete dub.":"呢份預覽唔會標示為完整配音成品。",
 "The full recording does not fit the available time.":"完整錄音仍然放唔入可用時段。",
 "A reliable translation could not be confirmed.":"未能確認可靠嘅翻譯稿。",
 "The original voice reference could not be used reliably.":"未能可靠使用原裝聲線參考。",
 "A usable voice recording could not be generated.":"未能生成可用嘅配音錄音。",
 "The spoken language or completeness could not be confirmed.":"未能確認錄音語言或者內容完整性。",
 "Detailed positions are available in the exported debug report.":"詳細位置可喺匯出嘅除錯記錄查看。",

 "Preview saved — dubbing incomplete":"預覽已保存・配音未完整",
 "Automatic repair finished. This labelled preview still contains incomplete dialogue.":"自動修復已完成；呢份已標示嘅預覽仍有未完成對白，唔係完整成品。",
 "Missing dialogue lines":"句缺聲",
 "Unfinished dialogue lines":"句對白未完成",
 "Show preview":"顯示預覽檔案",
 "Play preview":"播放預覽",
 "Export destination":"成品輸出位置","Working files":"工作檔案","Not exported. Working recordings are retained for repair.":"尚未匯出成品，工作錄音已保留供修正。",
 "New workflow entries use this language. Earlier entries and raw model output are kept.":"新嘅流程紀錄會使用呢個語言；先前紀錄同模型原始輸出會保留。",
 "Checking selected files…":"正在核對所選檔案…",
 "Clearing selected files…":"正在清理所選檔案…",
 "Finishing cleanup…":"正在完成清理…",
 "Cleanup progress":"清理進度",
 "Files processed":"已處理檔案",
 "Space freed":"已釋放空間",
 "Files not removed":"未能移除檔案",
 "Please keep the app open until cleanup finishes.":"清理完成之前，請保持 App 開啟。",
 "Cleanup complete":"清理完成",
 "Files removed":"已移除檔案",
 "Downloaded models, runtimes, original videos and finished exports were kept.":"已保留下載模型、執行環境、原片同輸出成品。",
 "Files in use may need another try. Scan again to review what remains.":"使用中嘅檔案可能需要稍後重試。可重新掃描，檢視剩餘檔案。",
 "Done":"完成",
 "Scan again":"重新掃描",
 "Cleanup did not finish":"清理未能完成",
 "Scan again to check what remains before retrying.":"重試之前，請先重新掃描剩餘檔案。",
 "Counting temporary files. Nothing is removed during this scan.":"正在點算暫存檔案；掃描期間唔會移除檔案。",

 "Scanning application storage…":"正在掃描 App 資料目錄…",
 "Estimated space to free":"預計可釋放空間",
 "Scans the app storage folders directly, including old previews and interrupted work that is no longer in the list.":"直接掃描 App 自己嘅資料目錄，包括舊版預覽同已離開清單嘅中斷工作資料。",
 "Rebuildable temporary files":"可重新產生嘅暫存",
 "Package download cache":"套件下載快取",
 "Compiled cache":"編譯快取",
 "No rebuildable cache found.":"未發現可重建暫存。",
 "Shared files may free less space. Downloaded models, runtimes, source videos and final movies are kept.":"共用檔案可能釋放較少空間。已下載模型、執行環境、原片同輸出影片會保留。",
 "Unlinked working data":"未連結嘅工作資料",
 "These folders are not linked to the current queue or saved projects. They may contain recordings from an interrupted conversion. Select only if you no longer need to resume or edit them.":"以下資料夾未連結目前清單或已儲存專案，可能包括中途中斷嘅錄音。確定唔再需要繼續處理或編輯，先剔選移除。",
 "Recordings and working data":"錄音及工作資料",
 "Saved project references could not be checked. Working data is protected; only rebuildable caches can be cleaned.":"未能核對已儲存專案記錄，工作資料會保留；只可清理能夠重新產生嘅暫存。",
 "Clear selected files":"清理所選檔案",

 "Current status (JSON)":"目前狀態（JSON）",

 "Clear temporary files":"清理暫存",
 "Removes generated video previews and OCR images from completed projects. They are recreated when needed.":"清除已完成專案嘅影片預覽副本同 OCR 圖片；需要時會重新產生。",
 "Keeps original videos, exports, models, project scripts and all recording versions. To remove recording work files too, remove the completed project from the list; finished exports are preserved.":"保留原片、成品、模型、專案台詞同所有錄音版本。若要連錄音工作檔一併移除，可喺清單移除已完成專案；輸出成品會保留。",
 "OCR images":"OCR 圖片","Video previews":"影片預覽副本","Temporary files cleared":"暫存已清理","Some files could not be cleared":"部分檔案未能清理",

 "Lightweight setup":"精簡組合",
 "Smaller translation and recognition models; GPT V2 remains the voice engine. Accuracy, names and voice expression may need more review.":"採用較小翻譯及辨識模型；配音仍使用 GPT V2。準確度、人名同聲線表情可能需要較多覆核。",

 "One selected version per purpose. Remove other versions below.":"每個用途只需揀一個版本。其他已下載版本可喺下方移除。",
 "Change selected models":"更換目前模型",
 "Source dialogue recognition":"原聲對白辨識",
 "Dubbing verification":"配音核對",
 "Expert mode keeps extra downloads. Remove unused versions in Model centre.":"專家模式會保留額外下載；可喺模型中心移除唔再使用嘅版本。",
 "Currently selected":"目前使用",
 "Additional downloaded version":"額外已下載版本",
 "Used by a pending job":"待處理工作使用中",
 "Repair / download again":"修復／重新下載",
 "Select another model before removing this version.":"請先揀另一個模型，再移除此版本。",
 "A waiting or paused job still uses this model.":"仍有等待或暫停嘅工作使用此模型。",
 "Remove this downloaded version":"移除此已下載版本",
 "No downloaded models":"未下載模型",
 "Remove downloaded model":"移除已下載模型",
 "Storage to free":"可釋放空間",
 "Only this downloaded model is removed. Source videos, projects, exports and runtimes are kept.":"只移除此下載模型；原片、專案、成品同執行環境都會保留。",
 "Files shared with another model are kept.":"其他模型共用嘅檔案會保留。",
 "Model removed":"模型已移除",

 "English speech":"英語辨識",
 "Source speech":"原聲辨識",
 "Bilingual learning":"雙語學習",
 "Automatic":"自動",
 "Original text subtitles are kept when available. Burnt-in captions are not duplicated.":"如有獨立原裝文字字幕會保留；燒錄字幕唔會重複建立。",

 "Source language":"原聲語言",
 "Detecting source language…":"正在辨識原聲語言…",
 "Detected language":"偵測到語言",
 "No source language was found, so this app is working in Japanese. Check it before export.":"偵測唔到原聲語言，所以呢次用日文處理。輸出前請檢查。",
 "Convert this language":"確認並轉換",
 "English source":"英文原文",
 "Chinese source":"中文原文",
 "Korean source":"韓文原文",
 "Original dialogue":"原聲對白",
 "Original audio":"原聲音軌",
 "English original":"英文原聲",
 "Keep original audio track":"保留原聲音軌",
 "Original audio, music and sound effects are preserved automatically.":"自動保留原聲音軌、背景音樂同音效。",
 "English source: generate Cantonese dubbing and Cantonese subtitles only.":"原聲係英文：只生成廣東話配音同廣東話字幕。",
 "Translate this source into the selected Cantonese / English output. Other source languages use Normal mode with independent voice references.":"將原聲翻譯成所選嘅廣東話／英文。其他原聲語言會使用一般模式、逐句獨立原聲參考。",
 "Experimental source-language support. Accuracy and voice imitation depend on the models.":"其他原聲語言屬實驗支援；翻譯準確度同聲線模仿效果視乎模型。",
 "The detected source language is not supported by the selected voice engine.":"所選配音引擎暫時唔支援偵測到嘅原聲語言。",
 "Source language could not be confirmed. Check the audio language or repair speech recognition setup.":"未能確認原聲語言，請核對音軌語言或修復語音辨識部署。",
 "Unconfirmed":"未能確認",
 "French":"法文","Spanish":"西班牙文","German":"德文","Italian":"意大利文","Portuguese":"葡萄牙文","Russian":"俄文","Arabic":"阿拉伯文","Hindi":"印地文","Thai":"泰文","Vietnamese":"越南文","Indonesian":"印尼文","Dutch":"荷蘭文","Ukrainian":"烏克蘭文","Turkish":"土耳其文","Japanese":"日文","Korean":"韓文","Chinese":"中文",

 "Choose Cantonese, English or both. Audio and subtitles are configured automatically.":"揀廣東話、英文或雙語，音軌同字幕會自動設定。",
 "Japanese audio, music and sound effects are preserved automatically.":"自動保留日文原聲音軌、背景音樂同音效。",
 "Original subtitles (when available)":"原裝字幕（如有獨立文字字幕）",
 "Restore automatic subtitles":"還原自動字幕設定",
 "Subtitles follow the dubbing language automatically. Bilingual output includes separate Cantonese and English tracks plus a combined learning track. Original text subtitles are kept when available; burnt-in captions are not duplicated.":"字幕會跟隨配音語言自動設定。雙語輸出包括獨立廣東話、英文同雙語學習字幕；有獨立原裝文字字幕先會保留，唔會重複建立燒錄字幕。",

 "sec":"秒",
 "Roles & source references":"角色與原聲參考",
 "These are source references for individual lines, not identified characters.":"以下係各句獨立原聲參考，唔代表已識別為唔同角色。",
 "Reference voices and character profiles for this project.":"本專案使用嘅參考聲線及角色資料。",
 "About full AI character analysis":"關於完整 AI 角色分析",
 "Find a reference":"尋找參考錄音",
 "Search line number, name or transcript":"搜尋句子編號、名稱或原文",
 "No matching references":"找不到相符參考",
 "Line":"第",
 "Source voice":"句原聲",
 "Source reference":"逐句原聲參考",
 "Character reference":"角色參考",
 "References":"項參考",
 "Confirmed":"已確認",
 "Unconfirmed":"待確認",
 "Candidate":"候選",
 "Character analysis":"角色分析",

 'I agree to the media, voice and model terms':'我同意影片、聲音及模型使用條款',
 'Read use conditions':'閱讀使用條款',
 'Drama 3 uses the Fish Audio Community License v1.0. Model terms are separate from the MIT application licence.':'Drama 3 採用 Fish Audio Community License v1.0；模型條款與本程式的 MIT 授權分開適用。',

 "Compatible":"符合要求",
 "Available model budget":"模型可用預算",
 "System reserve":"系統預留",
 "No compatible setup is available. Check the memory and platform requirements above.":"暫無相容部署方案，請查看上方記憶體同平台要求。",
 "Best Cantonese results in our listening tests":"試聽測試中廣東話效果最佳",
 "Lower memory; voice expression may differ":"記憶體要求較低，聲線表情可能有差異",
 "Smaller translator; more review may be needed":"翻譯模型較小，可能需要較多覆核",
 "Retired":"已停用",
 "File conversion details":"檔案轉換資料",
 "Conversion quality":"轉換品質",
 "Detected hardware":"已偵測硬件",
 "Highest quality":"最高品質",
 "Balanced":"平衡",
 "Memory saving":"節省記憶體",
 "Recommended for this computer":"本機建議",
 "Available":"可使用",
 "Unavailable":"未能使用",
 "System memory":"系統記憶體",
 "Dedicated GPU VRAM":"獨立顯示卡 VRAM",
 "GPU inference unavailable; model memory is checked against system RAM.":"此顯示卡暫未能用作模型推理；模型記憶體按系統 RAM 計算。",
 "Unified memory":"統一記憶體",
 "System RAM":"系統 RAM",
 "Estimated peak model memory":"模型預計最高記憶體用量",
"Custom setup · compare memory":"自訂模型・比較記憶體",
 "Estimated memory usage":"預計記憶體用量",
 "Models run in sequence; the figure is the largest selected model, not the sum.":"模型會依次執行；顯示嘅係所選模型中最大嘅一個，唔係全部相加。",
 "Dedicated GPU VRAM could not be verified. Deployment is blocked until it can be measured.":"未能確認獨立顯示卡 VRAM 容量；確認前暫停部署。",
 "This model combination exceeds the available memory. Choose a smaller model.":"呢個模型組合超過可用記憶體，請揀較細嘅模型。",
 "system RAM":"系統 RAM",
 "unified memory":"統一記憶體",
 "CPU / GPU acceleration not confirmed":"CPU／GPU 加速尚未確認",
  "CPU only":"只用 CPU",
 "The best Cantonese results tested so far use full Drama 3 + Qwen 35B on Apple Silicon with 64 GB memory. Smaller setups may differ in expression, pronunciation and translation detail.":"目前實測廣東話效果最佳嘅組合，係 Apple Silicon 64 GB 記憶體配合完整 Drama 3 同 Qwen 35B。較小規格組合喺聲線表情、發音同翻譯細節方面可能有差異。",
 "SCKC’s best Cantonese results so far: full Drama 3 + Qwen 35B on Apple Silicon with 64 GB memory. Other hardware and model formats have not been shown to match these results.":"目前實測廣東話效果最佳：Apple Silicon 64 GB 記憶體，完整 Drama 3 + Qwen 35B。其他硬件同模型格式尚未證實可達到相同效果。",
 "GPT-SoVITS V2 Pro Plus + Qwen 9B. A lower-memory alternative; voice expression, pronunciation and translation detail may differ from the highest-quality setup.":"GPT-SoVITS V2 Pro Plus + Qwen 9B。較低記憶體嘅替代方案；聲線表情、發音同翻譯細節可能同最高品質組合有差異。",
 "GPT-SoVITS V2 Pro Plus + Qwen 4B. Uses a smaller translation model; names, context and translation detail may need more review.":"GPT-SoVITS V2 Pro Plus + Qwen 4B。使用較小翻譯模型；人名、語境同翻譯細節可能需要較多覆核。",
 "Memory requirements are estimates with system headroom. Models run in sequence. Setup verifies the actual runtime before use.":"記憶體要求係包含系統預留嘅估算。模型會依次執行，部署時會驗證實際執行環境。",
 "CUDA is for NVIDIA. AMD acceleration depends on the supported ROCm card and driver; Intel uses CPU in this build. Video encoding support is checked separately.":"CUDA 適用於 NVIDIA。AMD 加速需要相容嘅 ROCm 顯示卡同驅動；此版本嘅 Intel 使用 CPU。影片編碼加速會獨立檢查。",
 "Not enough system memory":"系統記憶體不足",
 "This model is awaiting licence verification":"呢個模型仍待確認授權，暫時未能下載",
 "Not enough dedicated GPU memory":"獨立顯示記憶體不足",
 "Not enough memory available for models":"模型可用記憶體不足",
 "Full Drama 3 GPU support is not available in this Windows build":"此 Windows 版本尚未提供完整 Drama 3 GPU 支援",
 "Intel Macs are not supported":"不支援 Intel Mac",
 "This combination is not supported on this computer":"本機未能使用此模型組合",

 "Search topics…":"搜尋功能或問題…",
 "Help centre":"使用手冊",
 "Search the manual":"搜尋使用手冊",
 "Search functions, settings or problems":"搜尋功能、設定或問題",
 "Chapters":"章節",
 "No matching chapters":"找不到相符章節",
 "Try a shorter search or another word.":"請縮短搜尋內容或改用其他字詞。",
 "Loading licence inventory…":"正在載入授權清單…",
 "The licence inventory is unavailable. Repair the app package and try again.":"授權清單無法使用，請修復程式套件後重試。",
 "Could not load licence information.":"未能載入授權資料。",
 "Try again":"重試",
 "Components":"元件",
 "No matching components":"找不到相符元件",
 "No separate notice text was supplied; see the component origin and licence identifier.":"未提供獨立授權文字，請參閱元件來源及授權標示。",
 "Workflow summary":"流程摘要",
 "Remove all downloaded models":"移除所有已下載模型",
 "Downloaded models and runtimes will be removed. Projects, source videos and finished exports are kept.":"將移除下載模型及執行環境，保留專案、原片及完成成品。",
 "All app-managed model downloads and partial files will be removed. Projects, source videos, finished exports and runtimes are kept.":"將移除程式管理的所有模型及未完成下載，保留專案、原片、完成成品及執行環境。",
 "Files":"個檔案",
 "Open preview":"開啟預覽",
 "Close preview":"關閉預覽",
 "Retry preview":"重試預覽",
 "Preview is off":"預覽已關閉",
 "Preview could not be opened":"未能開啟預覽",
 "Your project is safe. Retry preview or continue with it off.":"專案資料已保留。可重試預覽，或保持關閉繼續製作。",
 "Preparing a compatible copy. Conversion continues separately.":"正在準備相容預覽副本，影片轉換會獨立繼續。",
 "Open preview when you want to watch. Your assistant will keep you company.":"想觀看時才開啟預覽，助手會在這裏陪你整理工作。",
 "Your theme assistant is organising the studio":"目前主題助手正在整理配音工作室",

 "Model centre: repair downloads":"模型中心：修復下載","Repair download checks checksums and downloads only missing or damaged files. Download again fetches fresh copies and verifies them before replacing current model files. Both operations keep your chosen engines and projects. Pause conversion before starting model maintenance.":"「修復下載」會校驗檔案，只補下載缺少或損壞嘅部分；「重新下載」會下載全新副本，驗證後先取代現有檔案。兩種操作都會保留所選引擎同專案；開始前請先暫停轉換。",
 "Starting download…":"正在開始下載…",
 "Checking model choices…":"正在載入模型選項…",
 "Checking download plan…":"正在檢查下載方案…",
 "Repair download":"修復下載",
 "Download again":"重新下載",
 "Model size":"模型容量",
 "Missing files":"缺少檔案",
 "Status":"狀態",
 "Actions":"操作",
 "Repairing / downloading model…":"正在修復／下載模型…",
 "Verifying model files…":"正在驗證模型檔案…",
 "Checks every file and downloads only missing or damaged files. Current model choices and projects are kept.":"會核對每個檔案，只下載缺少或損壞嘅部分；保留目前模型選擇同專案。",
 "Downloads fresh copies into a staging folder. Existing model files are kept until the new files have passed checksum verification.":"會先喺暫存資料夾下載全新副本，通過檔案校驗後先取代現有模型。",
 "Model files verified":"模型檔案已驗證完整",
 "Model repair failed. See Terminal for details.":"模型修復未完成，請到終端機查看詳情。",
 "Download paused":"下載已暫停",
 "Model / setup output":"模型／部署紀錄",

 "Previous line":"上一句","Next line":"下一句",
 "Additional voice engines":"額外配音引擎",
 "Default track":"預設音軌",
 "Recording to use":"將採用嘅錄音",
 "Stop playback":"停止播放",
 "No captions":"關閉字幕",
 "Full AI review required":"需要完整 AI 檢測模式",
 "Roles and shared voice references require Full AI review. Choose Expert mode → Production defaults → More options → Full AI review before starting a new conversion. Full AI review takes approximately three times as long as Normal mode; actual time varies with hardware, video length and optional visual analysis. Existing results are kept when you change this setting.":"角色分析及共用角色參考聲線需要啟用「完整 AI 檢測模式」。請喺專家模式 → 製作預設 → 更多選項，選擇「完整 AI 檢測模式」，再開始新轉換。處理時間約為一般模式嘅三倍；實際時間視乎電腦效能、影片長度同有冇啟用影像分析。更改設定會保留現有成果。",
 "Normal and High speed modes imitate the source voice per line. Existing reference samples do not mean full character analysis has been completed.":"一般及高速模式會逐句模仿原裝聲線。已有參考錄音唔代表已完成完整角色分析。",
 "Create a separate audio track for each selected engine and dubbing language in one conversion. Engines run in sequence to limit memory use. Extra engines need their models installed and increase processing time.":"一次轉換會為每個所選引擎及配音語言生成獨立音軌。引擎會依次執行，控制記憶體用量。額外引擎需要先安裝相應模型，並會增加處理時間。",
 "Interface mode and production mode":"介面模式與製作模式",
 "Basic and Expert are two views of the same projects. Normal, High speed and Full AI review control how a new conversion is processed. Changing the view does not restart a job or change an already submitted job.":"基本模式同專家模式共用同一批專案；一般、高速及完整 AI 檢測模式則決定新轉換嘅處理方式。切換介面唔會重啟工作，亦唔會更改已提交工作嘅設定。",
 "Basic mode: automatic conversion":"基本模式：自動轉換",
 "Add one or more videos using Add videos in the top workspace header, or drop them into the window. Choose one voice engine, dubbing languages and output subtitles. Keep Japanese audio if wanted, then choose Start conversion. For a paused job, Resume continues with its original settings.":"喺工作區上方按「加入影片」，或將一條或多條影片拖入視窗。選擇一個配音引擎、配音語言同輸出字幕；有需要可保留日文原聲音軌，再按「開始轉換」。已暫停工作按「繼續處理」會沿用原本提交嘅設定。",
 "Follow, listen and find the output":"跟隨進度、試聽及開啟成品",
 "Milestones show the current stage and time spent. Follow processing moves the preview to the current line. Turn it off to browse freely. Listen plays the generated recording; Play original plays the Japanese source. After completion, Play output opens the finished movie and Show file reveals its folder. Projects and exports keeps the time record; Back to preview returns to editing.":"關卡會顯示目前階段同已用時間。「跟隨處理」會將預覽移到正在處理嘅對白；取消勾選就可以自由瀏覽。「試聽」播放已生成錄音，「日文原聲」播放原片聲音。完成後按「播放成品」或「顯示檔案」開啟輸出影片或所在資料夾。「專案及輸出」會保留時間紀錄，按「返回預覽」可返回剪輯。",
 "Expert mode: edit and compare":"專家模式：編輯及比較",
 "Select Edit, then click a dialogue clip in the timeline. Choose HK or EN to edit that dubbing script. Listen compares recordings; Retake lets you choose an engine and generate just that line; Adjust changes timing and trimming. Use recording adopts the engine shown under that button. Save draft keeps your edits; Export video creates a new version. Earlier exports and recordings are retained.":"進入「剪輯」，喺時間線點選對白，再選 HK 或 EN 編輯相應配音台詞。「試聽」可比較錄音；「重錄」可選擇引擎，只重新生成本句；「調整」可修改時間同裁剪。「採用錄音」會使用按鈕下方列明嘅引擎版本。「儲存草稿」保存修改，「匯出影片」建立新版本，先前成品同錄音會保留。",
 "Expert mode: multiple voice engines":"專家模式：多引擎配音",
 "Open Production defaults, or Edit → Production. Expand Additional voice engines and select the engines to include. The main Voice engine supplies the default track. A new conversion generates a separate track for every selected engine and dubbing language, sequentially to limit memory use. Install models for extra engines through Model centre → Add / switch model first. Selecting engines does not add tracks to an already running or resumed job.":"打開「製作預設」或「剪輯 → 製作」，展開「額外配音引擎」並勾選所需引擎；上方「配音引擎」係預設音軌。新轉換會按所選引擎及配音語言，依次生成獨立音軌以控制記憶體用量。請先經「模型中心 → 新增／切換模型」安裝額外引擎嘅模型。更改選擇唔會向進行中或繼續處理嘅工作加入音軌。",
 "Recommended for everyday conversion. Imitates the Japanese source voice per line, checks missing speech, names and language locally, and preserves Japanese OP / ED. It does not run full character or visual analysis.":"建議日常轉換使用。逐句模仿日文原裝聲線，局部檢查缺聲、人名同語言，並保留日文 OP／ED；唔會執行完整角色或影像分析。",
 "Pause, resume and remove":"暫停、繼續及移除",
 "Pause & save before quitting during conversion. Resume keeps the submitted settings; new choices apply to new conversions. Remove opens a confirmation before clearing that project’s processing files. Original videos, completed exports and downloaded models are kept.":"轉換途中退出前先按「暫停並保存」。「繼續處理」會沿用已提交設定，新選項會套用到新轉換。「移除」會先要求確認，再清除該專案嘅處理檔案；原片、已完成成品同已下載模型會保留。",
 "Log source":"紀錄來源",
 "Errors only":"只顯示錯誤",
 "Process output":"程序詳細紀錄",
 "Application process":"應用程式紀錄",
 "MLX translation":"MLX 翻譯紀錄",
 "Ollama translation":"Ollama 翻譯紀錄",
 "Export debug report":"匯出除錯記錄",
 "Debug report saved":"除錯記錄已儲存",
 "Copied":"已複製",

 'Remove project':'移除專案','Pause processing before removing a project.':'請先暫停處理，再移除專案。','Project removed. Source videos and exports were kept.':'專案已移除，原片同輸出成品已保留。','Project removed from the list. Some processing files were kept because cleanup could not be completed. Source videos and exports were kept.':'已從清單移除專案；部分工作檔未能安全清理，已予保留。原片同輸出成品亦已保留。',
 'Verifying downloaded files…':'正在驗證已下載檔案…','Using downloaded files':'正在沿用已下載檔案','Connecting / resuming…':'正在連線／繼續下載…','Loading and checking models…':'正在載入及檢查模型…',
 'Review notes':'項覆核提示',
 "Downloading & preparing…":"正在下載及準備…",
 "Ready to use":"可以使用",
 "One-click setup":"一按準備",
 "Preparing download…":"正在準備下載…",
 "Checking and preparing local files…":"正在檢查及準備本機檔案…",
 "Pause download":"暫停下載",
 "Your selected models are ready. Existing files are reused.":"所選模型已就緒，會沿用已下載檔案。",
 "The app chooses one suitable model per purpose for your computer.":"App 會按電腦能力，為每個用途選一個合適模型。",
 "Check / repair files":"檢查／修復檔案",
 "Download & prepare":"下載並準備",
 "Prepare to use":"一按準備使用",
 "Models and download size":"模型及下載容量",
 "To download":"需要下載",
 "Manage models":"管理模型",
 "Change models":"更改模型",
 "Add / switch model":"新增／切換模型",
 "Voice generation":"配音生成",
 "Language check":"語言檢查",
 "The current model stays available until the new download is verified.":"新模型下載及驗證成功前，會保留目前模型。",
 "Expert mode keeps additional models.":"專家模式會保留額外模型。",
 "Remove replaced models after successful setup":"成功後移除已取代嘅舊模型",
 "Models used by pending jobs or kept in Expert mode are retained.":"待處理工作仍使用嘅模型，以及專家模式保留嘅模型，唔會移除。",
 "Download & switch":"下載並切換",
 "Use selected models":"使用所選模型",

 'Cantonese + English together (learning)':'廣東話＋英文同時顯示（學習用）',
 'Your theme assistant walks, reads, records and waves':'主題助手行走、讀稿、錄音同揮手',
 'Normal mode':'一般模式','Full AI review':'完整 AI 檢測模式','More options':'更多選項',
 'AI auto repair':'AI 自動修復',
 'Standard mode keeps the first recording. It records again only when a recording has no sound.':'標準模式會保留第一條錄音；只有完全冇聲先會補錄。',
 'AI auto repair checks finished recordings and applies bounded repairs. Alternate voice and system voice fallback need AI auto repair. Full AI review adds slow frame analysis.':'AI 自動修復會檢查已完成嘅錄音，並作有限度修復。嘗試其他配音模型同系統聲線後備都要開啟 AI 自動修復。完整 AI 覆核會增加畫面分析時間。',
 'Normal mode checks missing speech, names and language, and keeps Japanese OP / ED.':'一般模式局部檢查缺聲、人名及語言，OP／ED 保留日文原聲。',
 'Full AI review takes longer. Original recordings are retained.':'完整 AI 覆核會增加時間，原錄音保留。',

 'Basic mode':'基本模式','Expert mode':'專家模式','Current mode':'目前模式','Switch to':'切換至','Welcome':'首頁','Quick guide':'使用教學','About & licences':'關於與授權',
 'Your anime. A whole new voice.':'你嘅動畫，另一把聲音。','Hong Kong Cantonese · Mandarin · English · Just for fun':'香港廣東話 · 普通話 · English · Just for fun',
 'Welcome to your dubbing studio':'歡迎返到聲演工作室','Bring an episode. Pick a voice. Hear your characters in a new language.':'放入動畫，揀把聲，睇角色講你嘅語言。',
 'Choose an engine and subtitles. Start automatic production.':'揀引擎同字幕，一按自動製作。','A timeline, individual auditions, retakes and detailed editing.':'時間線、逐句試聽、重錄同精細編輯。',
 'Interface language':'介面語言','Enter the studio':'進入工作室','Local models & setup':'本機模型與部署','Review download plan':'檢視下載方案','Installed packages':'已下載套件',
 'Download missing components':'下載缺少嘅元件','Prepare runtime':'準備執行環境','Runtime ready':'執行環境已就緒','Checking your computer…':'正在檢查電腦…',
 'Video queue':'影片清單','Add videos':'加入影片','Preview & listen':'預覽與試聽','Production settings':'製作設定','Voice engine':'配音引擎','Dubbing languages':'配音語言',
 'Hong Kong Cantonese':'香港廣東話','English':'英文','Both languages':'雙語','Keep Japanese audio track':'保留日文原聲音軌','Output subtitles':'輸出字幕','Original subtitles':'原片字幕',
 'Standard':'標準模式','High speed':'高速模式','Production mode':'製作模式',
 'Preview captions':'預覽字幕','Follow processing':'跟隨處理','Play original':'日文原聲','Listen':'試聽','Retake':'重錄','Adjust':'調整','This line':'本段試聽',
 'Preparing preview without re-encoding…':'正在準備預覽，毋須重新壓片…','Preparing compatible preview…':'正在準備相容預覽…','Reading video…':'正在讀取影片…','Copying cloud video into local cache…':'正在將雲端影片複製到本機暫存…','Starting…':'正在啟動…','Resume all unfinished videos':'繼續全部未完成影片',
 'Start remaining videos':'開始餘下影片','Start conversion':'開始轉換','Start all waiting':'開始全部待處理','Pause & save':'暫停並保存','Resume':'繼續處理','Produce a new version':'製作新版','Waiting':'等待','Paused':'已暫停','Processing':'處理中','Complete':'已完成','Needs attention':'需要處理',
 'prepare':'準備','recognition':'日語辨識','roles':'聲線分析','translation':'翻譯','voice':'配音','repair':'修復／核對','export':'匯出',
 'Total processing':'累計處理','This run':'本次','Estimating remaining time…':'正在估算剩餘時間…','Remaining':'預計剩餘','Ready when you are':'準備好就可以開始','No videos yet':'未加入影片',
 'Drop one or more episodes here':'將一條或多條影片拖放喺度','Your original videos stay in their current folder.':'原片會保留喺原本嘅位置。','No dialogue at this position':'呢個位置冇對白','Waiting for recording':'等待生成','Available':'可試聽','Output saved':'成品已保存','Play output':'播放成品','Show file':'顯示檔案','Back to preview':'返回預覽',
 'Edit':'剪輯','Roles':'角色','Review report':'校對報告','Produce':'製作匯出','Work queue':'工作佇列','Terminal':'終端機','Production defaults':'製作預設','Model centre':'模型中心','Preferences':'偏好設定','Projects and exports':'專案及輸出',
 'Show navigation':'顯示工作選單','Show video list':'顯示影片清單','Show inspector':'顯示檢查器','Undo':'復原','Redo':'重做','Save draft':'儲存草稿','Export video':'匯出影片','Saved':'已儲存','Draft changed':'草稿已修改',
 'Dialogue':'對白','Picture':'畫面','Mix':'混音','Production':'製作','Japanese source':'日文原文','Dubbing script':'配音台詞','Caption override':'顯示字幕覆寫','Empty follows the dubbing script':'留空會跟配音台詞',
 'No script yet':'未有翻譯稿','Translated dialogue and recordings appear here as processing progresses.':'翻譯同配音會隨處理進度顯示喺呢度。','Original':'原聲','Separated':'分離聲音','Recording':'配音','Previous takes':'先前錄音版本','Failed recording':'未採用錄音','Listen to take':'試聽此版本','Accept this take':'採用此版本','Incomplete recordings stay available for comparison.':'不完整錄音會保留作比較。',
 'Generate this line':'重新生成本句','Use recording':'採用錄音','Chosen recording':'採用錄音','Source voice per line':'逐句模仿原裝聲線','Audio grouping':'按聲音分組','Reference strategy':'參考聲線方式',
 'Visual role analysis (slow, off by default)':'影像輔助角色分析（較慢，預設關閉）','Analyses frames and portraits for each dialogue. This can substantially increase processing time.':'會逐段分析畫面同角色頭像，可能顯著增加處理時間。',
 'Translation source':'翻譯來源','Audio and subtitles':'日文語音及原片字幕','Japanese audio only':'只用日文語音','Ignores OCR and original subtitles for translation.':'翻譯時唔使用 OCR 同原片字幕。',
 'OP / ED treatment':'片頭／片尾處理','Keep original Japanese':'保留日文原聲','Translate all dialogue':'翻譯所有對白','Processing range':'處理範圍','Full video':'全片','Start time (seconds)':'開始時間（秒）','Output folder':'輸出資料夾','Choose folder':'選擇資料夾','Automatic subtitles per video':'每條片自動選擇原片字幕',
 'Line':'對白','Start':'開始','End':'結束','Rate':'語速','Trim start':'前端裁剪','Trim end':'尾端裁剪','Enabled':'啟用','Role':'角色','Unassigned':'未指定','No roles yet':'未有角色資料','References appear after speech analysis.':'聲線分析完成後會喺呢度顯示參考錄音。','Reference transcript':'參考錄音原文','Reference audio':'參考錄音','Split clip':'分割影片','Add dialogue':'新增對白','Timeline':'時間線','Video':'影片','Japanese original':'日語原聲','Music / sound effects':'背景音樂／音效','Subtitles':'字幕','Dubbing window':'配音時段',
 'No review issues':'暫時冇校對項目','Review items appear when the worker reports a problem.':'處理程序報告問題時會喺呢度顯示。','Details':'詳情','History':'歷史版本','Refresh':'重新整理','Retry':'重試','Remove':'移除','Remove processing data? Completed exports and source videos will be kept.':'移除處理資料？會保留已完成成品同原片。',
 'Export a new version':'匯出新版本','Edits and retakes create a new version. Earlier recordings and exports are retained.':'修改同重錄會建立新版本，保留先前錄音同成品。','Clips':'影片片段','No project selected':'未選擇專案','Open a processed video from the list to edit its script.':'喺清單選擇已處理影片，就可以編輯台詞。',
 'Search logs':'搜尋紀錄','Copy logs':'複製紀錄','Follow latest':'跟隨最新','No logs yet':'暫時未有紀錄','Appearance':'外觀','System':'跟隨系統','Light':'淺色','Dark':'深色','Theme':'主題','Random theme at startup':'每次啟動隨機主題','Download management':'下載管理','Remove downloaded models':'移除已下載模型','Remove models & runtimes':'移除模型及執行環境','Repair / resume downloads':'修復／繼續下載','Purpose':'用途','Size':'大小','Installed':'已安裝','Missing':'未下載','Partially downloaded':'未下載完整','Download':'下載',
 'Text translation':'文字翻譯','Speech recognition':'語音辨識','Voice generation':'配音生成','Reference transcription':'參考聲音辨識','Audio classification':'分辨音樂及語音','Runtime':'執行環境','Role analysis':'角色分析','Background separation':'背景聲分離','Required download':'需要下載','All files will be checked; healthy packages are reused.':'會檢查現有檔案，沿用正常套件。',
 'Close':'關閉','Cancel':'取消','Confirm removal':'確認移除','Pause and close':'暫停並關閉','A task is running. Pause and save before closing?':'有工作進行中，要暫停保存後關閉？',
 'Made by SCKC':'由 SCKC 開發','Application licence':'應用程式授權','Third-party libraries & licences':'第三方程式庫與授權','Search components':'搜尋元件','Hong Kong Cantonese culture':'香港廣東話文化',
 'A hobby project by SCKC, created for the joy of reimagining anime through everyday Hong Kong Cantonese. AniCanto brings a familiar, expressive local voice to favourite stories and shares Cantonese culture with anime fans around the world. Translations may be imperfect; unexpected moments are part of the fun. English dubbing, original Japanese audio and switchable Cantonese and English subtitles make it easy to listen, explore and compare.':'AniCanto 係 SCKC 以興趣開發嘅動畫配音作品，希望透過香港日常廣東話，為熟悉嘅故事帶來親切、生動嘅演繹，並向世界各地動漫迷分享香港廣東話文化。翻譯未必完全準確，當中出乎意料嘅趣味亦係創作體驗嘅一部分。程式同時提供英文配音、日文原聲，以及可切換嘅廣東話同英文字幕，方便大家聆聽、探索同比較。',
 '1. Prepare your studio':'1. 準備工作室','Review the download plan, then install missing models. Existing healthy files are reused.':'檢視下載方案，再安裝缺少嘅模型；正常嘅現有檔案會沿用。','2. Bring an episode':'2. 加入影片','Add one or more videos. Choose a voice engine, dubbing languages and subtitles.':'加入一條或多條影片，選擇配音引擎、配音語言同字幕。','3. Start and listen':'3. 開始製作同試聽','Start conversion. Follow the milestones and audition completed lines while other work continues.':'開始轉換，透過關卡進度了解處理狀態，亦可以試聽已完成嘅對白。','4. Find your finished video':'4. 開啟成品','Play output or Show file opens the exported movie. Processing time remains in the project record.':'播放成品或按顯示檔案開啟輸出影片，專案會保留處理時間紀錄。',
 'Expert editing':'專家編輯','Select a timeline line to edit, audition or retake it. Save your draft and export a new version. Switching modes keeps the same project and settings.':'喺時間線揀一句對白，就可以編輯、試聽或重錄。儲存草稿後匯出新版本；切換模式會保留同一專案同設定。',
 'No server connection. Restart the app or repair the local runtime.':'本機處理程序未能連接；請重開程式或修復執行環境。','Preparing video preview…':'正在準備影片預覽…','This video could not be previewed. Conversion data is retained.':'未能預覽呢條影片，轉換資料會保留。','Model setup runs in the background. You can enter the studio and return here.':'模型部署會喺背景進行，可以進入工作室再返回呢度。',
 'Automatic subtitles + Japanese audio':'自動字幕＋日文原聲',
 'Japanese audio + screen OCR':'日文原聲＋畫面 OCR',
 'Listen to Japanese first, detect lower-screen subtitles automatically, then combine the evidence for translation. No manual crop is required.':'先聽日文原聲，自動定位畫面下方字幕，再整合 OCR 參考翻譯；唔需要手動畫框。',
 'Uses external or embedded text subtitles when available. Otherwise detects lower-screen OCR automatically. Japanese audio remains the primary source.':'優先使用外掛或內嵌文字字幕；搵唔到就自動偵測畫面下方 OCR。日文原聲仍然係主要依據。',
 'Subtitles are detected automatically. Without text tracks, lower-screen OCR is used alongside Japanese speech.':'自動偵測字幕；冇文字字幕軌時，會用畫面下方 OCR 配合日文原聲。'
};
Object.assign(zh,{"Model download sources & checksums": "模型下載來源與校驗碼", "Most models come from Hugging Face. Some Windows translation models come from Ollama; supporting code may come from GitHub. Each model keeps its own licence.": "大部分模型來自 Hugging Face；Windows 部分翻譯模型來自 Ollama，支援程式碼可能來自 GitHub。各模型分別適用本身嘅授權條款。", "These are expected SHA-256 checksums from this app version. They do not mean your installed files were just checked. Use Repair / download again in Model centre to verify installed files.": "以下係此 App 版本記錄嘅預期 SHA-256 校驗碼，唔代表剛剛校驗過已安裝檔案。請喺模型中心使用「修復／重新下載」校驗已安裝檔案。", "Search models, sources or filenames": "搜尋模型、來源或檔案名稱", "Download paused — licence review": "下載已暫停・授權核對中", "Retired version": "已停用版本", "Listed model": "模型清單項目", "Pinned revision": "固定版本", "Generated metadata — no download": "本機產生嘅設定檔・毋須下載", "Download source": "下載來源", "Copy source link": "複製來源連結", "Expected SHA-256": "預期 SHA-256", "No pinned checksum supplied": "未提供固定校驗碼", "No matching models": "沒有符合嘅模型", "Files": "個檔案", "Models": "個模型"});
Object.assign(zh,{"Download publisher": "下載版本發佈者", "Download repository": "下載倉庫", "Declared base model": "聲明嘅基礎模型", "Not recorded in the retained model card": "保留嘅模型資料未有記錄", "A download publisher may be a community converter, rather than the original model developer. Base-model names are shown only when recorded in the retained evidence.": "下載版本可能由社群轉換者發佈，唔一定係原模型開發者；基礎模型名稱只會按已保留嘅來源證據列出。", "This model download is paused for licence review. Existing files were kept. Choose a reviewed model variant.": "此模型下載因授權核對暫停；現有檔案已保留，請揀已核對嘅模型版本。"});
Object.assign(zh,{'Prepare models before starting conversion.':'請先完成模型準備，再開始轉換。'});
const phases={prepare:'Preparation',recognition:'Japanese speech',roles:'Voice references',translation:'Translation',voice:'Dubbing',repair:'Repair / review',export:'Export'};
Object.assign(zh,{"Automatic processing is running": "自動處理進行中", "Review status": "校對狀態", "AI repair runs automatically. These controls are optional fallbacks after pausing or completion.": "AI 會自動修復；以下只係暫停或完成後可揀嘅後備選項。", "Pending": "待處理", "Repaired": "已修復", "User choices": "用戶選擇", "Pause and save before changing a review choice.": "請先暫停保存，先可以更改校對選擇。", "The last attempt needs attention. Detailed process output is retained in Terminal.": "上次工作仍有問題，詳細程序紀錄保留喺終端機。", "Review checks pending": "校對檢查未完成", "No unresolved review issues": "沒有未解決校對項目", "No line-level issues reported": "暫未有逐句問題紀錄", "Review not available yet": "暫未有完整校對結果", "Processing and automatic checks are still running. This is not a quality pass.": "處理同自動檢查仍進行中，呢個唔代表品質通過。", "The completed automatic checks reported no unresolved lines.": "已完成嘅自動檢查沒有報告未解決對白。", "A complete quality verdict is not available. Processing details remain in Terminal.": "暫未有完整品質判定，處理詳情仍保留喺終端機。", "Recording too long": "錄音超出可用時段", "Translation missing": "欠缺翻譯稿", "Voice missing": "缺少配音", "Voice generation failed": "配音生成失敗", "Reference voice problem": "參考聲音有問題", "Language or completeness needs checking": "語言或完整度需要核對", "Automatic recovery": "自動修復", "Automatic repair in progress": "自動修復中", "Awaiting automatic recheck": "等待自動重新核對", "Not resolved": "仍未解決", "User choice saved": "已保存用戶選擇", "Dubbing needs attention": "配音需要處理", "Additional automatic recovery attempts recorded": "次額外自動修復已記錄", "Original audio selected for this line.": "本句已選擇保留原聲。", "Reported defects accepted for this recording.": "已明確接受呢段錄音嘅已報告缺陷。", "Export a new version to apply saved choices.": "匯出新版本先會套用已保存選擇。", "Original diagnostic evidence": "原始診斷證據", "Optional fallback": "可選後備處理", "Keep original Japanese voice": "保留日文原聲", "Keep original source voice": "保留來源原聲", "Accept a retained recording with defects": "接受有缺陷嘅保留錄音", "Remove my override": "移除我嘅覆寫選擇", "Retained recording": "保留錄音", "Reported defects": "有缺陷紀錄", "Listen to selection": "試聽所選錄音", "Save fallback choice": "保存後備選擇", "Repaired automatically": "已自動修復", "Confirm fallback choice": "確認後備選擇", "This line will keep its original source voice. The translated captions are retained.": "本句會保留來源原聲，翻譯字幕仍然保留。", "This recording may contain wrong pronunciation, a different language or missing words. Accepting it is your explicit editorial choice, not an AI quality pass.": "呢段錄音可能有讀音錯誤、語言唔同或漏字；接受係你明確嘅編輯選擇，唔代表 AI 品質通過。", "The saved override will be removed.": "已保存嘅覆寫選擇會移除。", "Earlier exports and recordings are retained. Export a new version to apply this choice.": "舊成品同錄音會保留，匯出新版本先會套用呢個選擇。", "Save choice": "保存選擇", "Fallback choice saved. Export a new version to apply it.": "後備選擇已保存，請匯出新版本套用。"});
export const translate=(text,lang)=>{const sourceMode=sourceModesTranslation(text,lang)||sourceModesTranslation(phases[text],lang);if(sourceMode)return sourceMode;const storage=storageTranslation(text,lang);if(storage)return storage;const prep=preparationTranslation(text,lang);if(prep)return prep;const editor=editorLocale(text,lang);if(editor)return editor;if(reviewLocale[lang]?.[text])return reviewLocale[lang][text];if(lang==='zh-HK')return zh[text]??text;const locale=localeData(lang);return locale?.ui[text]??locale?.ui[phases[text]]??phases[text]??text;};

Object.assign(zh,{"Initial voice attempt":"原本聲線首次生成","Try another installed voice model":"試用另一個已下載嘅配音模型","Download another voice model":"下載另一個配音模型","Download without switching":"只下載，不切換","Automatically try another installed voice model for failed lines":"失敗對白自動試用另一個已下載配音模型","Only verified target-language recordings replace the original take.":"只會用通過目標語言核對嘅錄音代替原本錄音。"});
Object.assign(zh,{"Download only":"只下載","Download":"下載","estimated memory":"預計記憶體","This model may not load on this computer. You can still download it without switching.":"呢個模型可能超出本機記憶體，載入時或會失敗；仍可只下載，唔會切換目前模型。"});
Object.assign(zh,{"CosyVoice 3 needs an NVIDIA GPU on Windows. Download only is still available.":"Windows 使用 CosyVoice 3 需要 NVIDIA GPU；仍可只下載，唔會切換目前模型。","The selected model may exceed this computer’s memory or is unavailable for use here. Download only is still available.":"所選模型可能超出本機記憶體，或者喺呢部電腦未能使用；仍可只下載。"});
Object.assign(zh,{"Target language restored; character voice differs":"已補回目標語言；角色聲線不同","Using a fallback voice":"使用後備聲線","Name pronunciation needs checking":"人名讀音需要核對","Pronunciation not confirmed":"讀音未確認"});

Object.assign(zh,{"Retry AI repair":"再次 AI 修復","Export a new version":"匯出新版影片","Repair reported lines only. Keep successful recordings and earlier exports.":"只修復有問題嘅對白，保留成功錄音同舊成品。","Save or export your edits before retrying automatic review.":"請先保存或匯出編輯，再重新進行自動修復。"});
Object.assign(zh,{"Starting AI repair…":"正在啟動 AI 修復…","Another task is finishing. Please try again in a moment.":"另一項工作仲喺度完成收尾，請稍後再試。"});

Object.assign(zh,{"Download only; deploy this voice engine before it can join automatic repair.":"只下載模型檔；完成配音引擎部署後先會參與自動補聲。"});
Object.assign(zh,{"External subtitles for this video":"本片外掛字幕","Automatic detection":"自動偵測","Import subtitle file":"匯入字幕檔","Replace subtitle file":"更換字幕檔","Remove subtitle file":"移除字幕檔","SRT, ASS, SSA or VTT. This file is used only for the selected video; source speech remains primary.":"支援 SRT、ASS、SSA 或 VTT；只用於目前選取嘅影片，仍以原聲對白為主要依據。","Subtitle file imported for this video.":"已為本片匯入字幕檔。","Automatic subtitle detection restored.":"已恢復自動偵測字幕。"});
Object.assign(zh,{"Listen to last failed recording":"試聽最後一次未通過錄音","Listen to selected / replacement recording":"試聽已採用／替代錄音","Heard in selected recording":"已採用錄音辨識結果","Heard in this attempt":"本次錄音辨識結果","Heard in last failed recording":"最後一次未通過錄音辨識結果","Retained rejected recording":"已保留嘅未通過錄音"});
Object.assign(zh,{"Review report":"校對報告","The finished video is in the output folder. Review and replace individual voices here when needed.":"正式影片已存入輸出資料夾。需要改善時，可喺度逐句試聽同更換錄音。","Apply choices and export new video":"套用選擇並輸出新版影片","Review notes":"校對提示","Repaired":"已修復","User choices":"用戶選擇","Needs attention":"需要留意","All dialogue":"全部對白","Showing":"顯示","Open All dialogue to listen to every saved recording.":"開啟「全部對白」可試聽所有已保存錄音。","No reported issue":"未有問題紀錄","Listen":"試聽","Original Japanese voice":"日語原聲","Original source voice":"來源原聲","Original mix":"原聲混音","Separated source voice":"分離後原聲","Separated voice":"分離後聲音","TTS recordings and failed attempts":"TTS 生成與失敗錄音","First generated recording":"首次生成錄音","Used in current export":"目前成品採用","Retained failed recording":"保留嘅失敗錄音","Generated recording":"生成錄音","No TTS recording was retained for this line.":"呢句未有可試聽嘅 TTS 錄音。","attempts have no playable audio file":"次嘗試冇可播放錄音檔","Voice used in the current export":"目前成品使用嘅聲音","Your selected recording":"你選擇嘅錄音","Original source voice used":"採用來源原聲","No dubbed recording selected":"未選擇配音錄音","Why this line was flagged":"點解標記呢句","This recording uses a bundled Cantonese / English voice, not the original character voice. Language repair does not confirm voice similarity.":"呢段採用內置廣東話／英文後備聲線，唔係原角色聲線；語言修復唔代表聲線相似。","Generate a new take for this line":"為呢句重新生成錄音","Choose a saved TTS recording":"揀已保存 TTS 錄音","Use selected recording":"採用所選錄音","Use original voice for this line":"呢句採用原聲","Previous":"上一頁","Next":"下一頁","The finished video is saved even when review notes remain.":"即使仍有校對提示，正式影片亦已保存。","Normal mode keeps the first audible take and only replaces a missing recording.":"一般模式預設採用首次有聲錄音；只會喺缺聲時替換。"});
Object.assign(zh,{"Saved choice pending a new video export.":"已保存選擇；輸出新版影片後先會套用。"});
// Review report: edit the saved words, choose the engine for one new take, and remove an unused recording.
Object.assign(zh,{"Dubbing words for this line":"呢句嘅配音台詞","Voice engine for a new recording":"新錄音使用嘅配音引擎","Save words":"儲存台詞","Remove this recording":"移除呢段錄音","Words saved. Generate a new take to record them.":"台詞已儲存；重新生成錄音先會照新台詞錄。","Recording removed. It stays in the discarded-recordings folder.":"錄音已移除；檔案移入呢條影片嘅「已移除錄音」(discarded-recordings) 資料夾。","Confirm recording removal":"確認移除錄音","The recording moves to the discarded-recordings folder of this video. Nothing else changes.":"呢段錄音會移入呢條影片嘅「已移除錄音」(discarded-recordings) 資料夾；其他內容不變。","The current export, your saved choices and the review notes stay as they are. This does not certify the line as correct.":"目前成品、你已保存嘅選擇同校對提示均不變；呢個動作唔代表確認呢句啱。","Remove recording":"移除錄音"});
Object.assign(zh,{"Review note":"校對提示"});
Object.assign(zh,{"Original English voice":"英語原聲","Normal mode prefers the first take, but retries confirmed language, missing-word and timing problems.":"一般模式優先採用首次錄音；確認語言、缺字或時間衝突時會重試。","Prefer the first take; repair confirmed errors and timing conflicts":"優先首次錄音；修復確認錯誤同時間衝突","Uncertain accents stay in the review report; confirmed defects trigger bounded retakes.":"口音未確定會記入校對報告；確認缺陷會有限度重錄。","Automatic subtitles + English audio":"自動字幕＋英文原聲","English audio + screen OCR":"英文原聲＋畫面字幕 OCR","English audio only":"只用英文原聲","English audio remains the primary source.":"以英文原聲為主要翻譯依據。","Keep original source":"保留原聲"});
Object.assign(zh,{"Production mode is locked until processing finishes.":"製作開始後模式會鎖定，完成先可以更改。"});
Object.assign(zh,{"Generic voice used":"已採用通用配音","When dubbing checks still fail":"配音檢查仍未通過時","Generic target-language voice from the script":"按翻譯稿使用通用目標語言聲線","First audible generated take":"首次有聲嘅生成錄音","Original source speech":"原片對白原聲","After automatic repair, unresolved lines use this fallback. If it has no audible audio, the app tries source speech and flags the line for review.":"自動修復後，未解決嘅對白會使用呢種後備。如果揀選嘅錄音冇聲，會試用原片對白並喺校對報告標示。"});
Object.assign(zh,{"Voice generation parameters":"配音生成參數","Voice model":"配音模型","Temperature":"隨機度","Top P":"Top P 採樣","Top K":"Top K 採樣","Repetition penalty":"重複抑制","Sampling steps":"採樣步數","Guidance":"提示強度","Inference steps":"生成步數","Speaking speed":"語速","Delivery style":"演繹風格","Neutral":"自然","Expressive":"生動","Urgent":"緊迫","Calm":"平靜","Reset model defaults":"重設此模型預設值","These settings affect new recordings only. They cannot force Cantonese or guarantee a matching voice.":"設定只影響新錄音；無法強制廣東話或保證聲線相似。","Voice parameters are locked until processing finishes.":"處理進行中，配音參數暫時鎖定。"});
Object.assign(zh,{"Voice model library":"配音模型清單","Select several models to download. Only the model marked In use is used for new dubbing.":"可一次揀多個模型下載；只有標示「使用中」嘅模型會用於新製作。","Available models":"可用模型","Select to download":"選取下載","Model size":"模型容量","Estimated memory":"預計記憶體","May not load on this computer":"可能無法喺此電腦載入","In use":"使用中","Use in production":"用於製作","Verify / repair":"校驗／修復","Selected":"已選","to download":"待下載","Download selected voice models":"下載所選配音模型","Downloading voice models…":"正在下載配音模型…","Manage downloads and choose one voice for production.":"管理模型下載，並揀選一個用於製作嘅配音模型。","Change production models":"更改製作模型","Voice used for new dubbing":"新製作使用嘅配音模型","Voice model version":"配音模型版本","TTS engine for production":"製作使用嘅 TTS 引擎","Workspace mode":"工作室模式","Dedicated GPU VRAM":"獨立顯示卡 VRAM","Unified memory":"統一記憶體","System RAM":"系統記憶體"});
Object.assign(zh,{"Choose one model for new dubbing. Download only keeps another model available without switching.":"揀一個模型用於新配音；「只下載」會保留另一個模型，但唔會切換製作設定。","Other production models":"其他製作模型","Download without switching":"只下載，不切換"});

Object.assign(zh,{"Missing voice": "缺少配音", "Words and language": "字句與語言", "Too long": "錄音過長", "Reference voice": "參考聲音", "Fallback voices": "替代聲音", "Other review notes": "其他覆核提示", "Checked by you": "已由你覆核", "Checked by me": "我已覆核", "Review later": "稍後處理", "Not reviewed yet": "尚未覆核", "Reopen review": "重新覆核", "Undo review decision": "復原覆核決定", "Review decision saved. Recordings and exports are unchanged.": "已儲存覆核狀態；錄音同成品保持原樣。", "Your review status is not an automatic quality pass and does not change the exported audio.": "人手覆核狀態唔等於自動品質通過，亦唔會改動成品聲音。", "Needs recording update": "錄音需要更新", "Regenerate affected lines": "只重生成受影響對白", "The script, role or reference changed. Earlier recordings remain available for comparison. Regenerate only affected lines.": "台詞、角色或參考聲音有改動；舊錄音保留供比較，只需重生成受影響對白。", "Last worker update": "上次程序回報", "Last progress change": "上次進度變動", "No recent progress message. The model may still be loading or working; this is not a confirmed stop.": "暫未收到新進度；模型可能仍載入或運算中，未能確認已停止。", "No matching review notes": "呢個分類冇覆核提示", "Review only flagged lines, compare the original and generated voice, then save a choice or regenerate. Export a new video to apply audio changes.": "先處理有提示嘅對白，比較原聲同配音，再選用錄音或重生成；匯出新影片先會套用聲音改動。"});

Object.assign(zh,{"Issue type": "問題類型", "All issue types": "全部問題類型", "No video has been exported yet. Review available evidence here; resume processing from the queue.": "尚未匯出影片；可以先覆核已有錄音，並由工作佇列繼續處理。"});

Object.assign(zh,{"Subtitle source": "字幕來源", "Manage subtitle files from Subtitle source above the preview.": "由預覽上方「字幕來源」管理外掛字幕。", "Subtitle selection is locked for this saved conversion. Finish the current version before changing its subtitle source.": "已保存嘅轉換會鎖定字幕來源；完成目前版本後先可以更換。"});

Object.assign(zh,{"Drama 3 processing": "Drama 3 運算方式", "Automatic · NVIDIA CUDA when available": "自動 · 可用時用 NVIDIA CUDA", "NVIDIA · CUDA": "NVIDIA · CUDA", "CPU · AMD / Intel / integrated graphics": "CPU · AMD／Intel／內置顯示卡", "CUDA reuses the same full Drama 3 Q2 weights. Only the acceleration program and libraries are added; a real speech test is required.": "CUDA 會共用完整 Drama 3 Q2 權重，只新增加速程式同函式庫；部署需要通過實際配音測試。", "Windows: full Drama 3 Q2 supports NVIDIA CUDA with CPU/RAM offload. AMD and integrated graphics use CPU for Drama 3. At least 32 GB system RAM is recommended.": "Windows：完整 Drama 3 Q2 可用 NVIDIA CUDA，部分運算及資料仍使用 CPU／RAM。AMD 同內置顯示卡使用 CPU 配音；建議最少 32 GB 系統 RAM。", "Model files": "模型檔案", "NVIDIA CUDA program & libraries": "NVIDIA CUDA 程式及函式庫", "Verified local files are reused. CUDA does not download a second copy of the Q2 model.": "已校驗嘅本機檔案會重用；CUDA 唔會再下載另一份 Q2 模型。", "Drama 3 uses both RAM and VRAM. These are planning estimates, not measured usage; setup verifies the split on this PC.": "Drama 3 同時使用 RAM 同 VRAM。圖表係部署估算，並非實測用量；部署時會喺此電腦驗證分配。", "full-drama-cuda-requires-nvidia-8gb": "NVIDIA CUDA 需要偵測到最少 8 GB 獨立 VRAM；可選 CPU。", "native-drama-full-cuda-needs-probe": "完整 Drama 3 CUDA 需要通過本機載入及配音測試。"});

Object.assign(zh,{"Checking and repair": "檢查與修復", "Normal-mode repair": "一般模式修復", "Restore missing audio and shorten overlong lines": "補缺聲及整理偏長對白", "Detailed automatic checking and repair": "詳細自動檢查及修復", "Audible first takes are retained. Missing audio is restored; measured overlong lines are shortened locally. Language and missing-word doubts do not trigger retakes.": "保留首輪有聲錄音；補缺聲，實際超時嘅對白局部改短。語言及漏句疑點唔會觸發重錄。", "Independent listening": "獨立覆聽", "Automatic · Apple MLX if installed": "自動・已下載時用 Apple MLX", "Apple MLX": "Apple MLX", "CPU compatibility": "CPU 相容模式", "Optional Whisper large-v3 model: about 3.1 GB. No automatic download. Completed checks are saved per recording and reused.": "可選 Whisper large-v3 模型約 3.1 GB；唔會自動下載。每句核對結果即時保存，未改動錄音會沿用。", "Download / verify Apple MLX Whisper": "下載／校驗 Apple MLX Whisper", "Finish with saved recordings": "用已保存錄音直接輸出", "Finishing with saved recordings; further automatic repair is skipped.": "正用已保存錄音輸出；跳過後續自動修復。"});

Object.assign(zh,{"Normal mode retains audible first takes, restores missing audio and shortens measured overlong lines. Keep Japanese OP / ED.": "一般模式保留首輪有聲錄音，補缺聲及局部改短超時對白；保留日文 OP／ED。"});

Object.assign(zh,{"Mainland Mandarin": "普通話", "Mainland Mandarin · Simplified Chinese": "普通話・簡體字幕", "Cantonese + English": "廣東話＋英文", "Cantonese + Mandarin": "廣東話＋普通話", "Mandarin + English": "普通話＋英文", "All three languages": "三種語言全部", "Translate this source into the selected Cantonese / Mandarin / English output. Other source languages use Normal mode with independent voice references.": "按所選設定翻譯成廣東話／普通話／英文。其他來源語言使用一般模式及逐句原聲參考。"});

Object.assign(zh,{"Choose Cantonese, Mandarin, English or a combination. Audio and subtitles are configured automatically.": "揀廣東話、普通話、英文或組合，音軌同字幕會自動設定。", "WenetSpeech-Yue supports Cantonese only. Choose another engine for Mandarin or English.": "WenetSpeech-Yue 只支援廣東話；普通話或英文請揀其他模型。", "Source speech timing needs checking": "原聲分句時間待覆核"});

Object.assign(zh,{"Unable to check local models": "無法檢查本機模型", "The setup check failed. This does not mean your models were deleted.": "準備狀態檢查失敗，唔代表你已下載嘅模型被刪除。", "Retry setup check": "重新檢查準備狀態"});

Object.assign(zh,{"Checking local models…": "正在檢查本機模型…"});

Object.assign(zh,{"Clean up downloads…": "清理下載內容…", "Clean up downloads": "清理下載內容", "Choose what to remove. Videos, projects and finished exports are kept.": "揀需要移除嘅內容。影片、專案同已完成作品會保留。", "Removal scope": "清理範圍", "Models only": "只移除模型", "Remove downloaded models and partial downloads. Keep the execution environments.": "刪除已下載模型同未完成下載；保留執行環境，下次只需補返模型。", "Models and execution environments": "模型及執行環境", "Remove all downloaded components. The next setup downloads models and prepares the environments again.": "清理全部已下載元件；下次使用需要重新下載模型同準備執行環境。", "Review removal": "檢視清理內容"});

Object.assign(zh,{"Project names and techniques": "專案人名與招式", "Locked terms guide translation. Original voice keeps the whole matching dialogue, not just the name. Existing recordings remain unchanged.": "鎖定詞彙用於翻譯；保留原聲會保留整句，唔只係人名。現有錄音保留。", "Japanese / source term": "日文／來源詞彙", "Cantonese name": "廣東話譯名", "Mandarin name": "普通話譯名", "English name": "英文譯名", "Term type": "詞彙類型", "Name": "人名", "Technique": "招式", "Lock term": "鎖定詞彙", "Keep whole source line": "整句保留原聲", "Add term": "加入詞彙", "Save project terms": "儲存專案詞彙", "Changes apply to new conversions or newly generated versions.": "改動會套用於新轉換或新生成版本。", "Audio recognition and file language label disagree. Listen and choose the actual source language.": "辨識結果同檔案語言標籤唔一致，請試聽並揀實際原聲語言。", "Source audio track": "來源音軌", "Actual spoken language": "實際原聲語言", "Source language and subtitles are separate. This choice is frozen when conversion starts.": "原聲語言同字幕分開設定；開始轉換後會鎖定本次選擇。", "Use selected source": "使用所選原聲", "Original laughter, cries and reactions": "原聲笑、喊及反應聲", "Preserved ranges": "段已保留", "Uncertain performances are not missing TTS. Listen to source and separated audio before keeping a source interval; it may contain original words.": "未確認表演聲唔等於缺少配音；請先比較原聲同分離聲，再決定保留時段，當中可能包含原語對白。", "Remove source interval choice": "取消保留呢段原聲", "Keep this source interval": "保留呢段原聲", "Update dubbing": "更新配音", "Keep the source analysis and scripts when updating recordings. Every export creates a new version.": "更新錄音時沿用原聲分析同配音稿，每次匯出都建立新版本。", "Update action": "更新方式", "Regenerate selected dialogue": "重新生成所選對白", "Regenerate all voices": "重新生成全部配音", "Add another audio track": "增加一條配音音軌", "Replace one audio track": "替換一條配音音軌", "Merge saved recordings only": "只合併已保存錄音", "Analyse and translate again": "重新分析及翻譯", "Existing track to replace": "選擇要替換嘅音軌", "Add or replace changes only the chosen track. Other tracks and previous movies are retained. Analyse again runs the full workflow.": "增加或替換只處理所選音軌，其他音軌同舊影片保留；重新分析會執行完整流程。", "Continue with this update": "執行更新", "Selected dialogue": "所選對白", "Back 10 seconds": "後退 10 秒", "Forward 10 seconds": "前進 10 秒", "Mute / unmute": "靜音／取消靜音", "Preview audio track": "預覽音軌", "Audio track": "音軌", "Full screen": "全螢幕", "Overall progress includes saved work. Current-stage counts show new processing.": "整體進度包括已保存工作；本階段句數先係今次新處理嘅進度。", "Locked name or technique needs checking": "鎖定人名或招式待核對", "Exact-input generation attempts": "相同輸入生成次數", "Change script or reference before retrying": "請先更改稿件或參考聲音再重試", "Moans cannot be independently confirmed by this classifier. Uncertain sounds remain for listening review.": "呢個分類器無法獨立確認呻吟聲；未確認聲音需要試聽覆核。"});

Object.assign(zh,{"Dubbing language": "配音語言", "Project terms saved": "專案詞彙已儲存"});

Object.assign(zh,{"Source speech processing": "原聲辨識運算", "Automatic hardware acceleration": "自動硬件加速", "Mac uses installed Apple MLX Whisper. Windows tries CUDA for supported NVIDIA runtimes; unsupported hardware keeps CPU.": "Mac 使用已安裝嘅 Apple MLX Whisper；Windows 按受支援 NVIDIA 執行環境嘗試 CUDA，唔支援時用 CPU。", "Hardware acceleration decisions": "硬件加速紀錄", "Apple MLX Whisper is shared by source timing and independent listening. Large-v3 setup includes its 3.1 GB download; completed checks are reused.": "原聲時間辨識同獨立覆聽共用 Apple MLX Whisper；large-v3 部署會包括約 3.1 GB 加速模型，已完成核對會沿用。", "Latest saved stage decisions, not live GPU utilisation. A selected provider alone does not prove that the whole model ran on GPU.": "以下係最近保存嘅階段紀錄，唔係即時 GPU 使用率；選用加速提供者唔代表整個模型都喺 GPU 執行。", "Source speech recognition": "原聲辨識", "Speaker mapping": "聲線配對", "Voice comparison": "聲線比對", "Visual analysis": "畫面分析", "CPU fallback": "CPU 後備處理", "Inference completed": "推理已完成", "Acceleration configured; inference not yet recorded": "已選運算路徑；尚未記錄完成推理", "Available accelerator budget": "可用加速記憶體預算", "System memory budget": "系統記憶體預算", "Observed ONNX node providers": "實測 ONNX 節點提供者", "No stages recorded yet. Decisions appear when a model is used.": "暫未有階段紀錄；使用模型時會記錄運算方式。", "Unsupported or numerically invalid accelerator paths keep CPU processing. Integrated graphics memory is not counted again as dedicated VRAM.": "唔支援或數值核對失敗嘅加速路徑會保留 CPU；內置顯示卡共用記憶體唔會重複計作獨立 VRAM。"});

Object.assign(zh,{"Ready to play": "可以播放", "Video player": "影片播放器", "Play video": "播放影片", "Press Play to watch this movie. Subtitles and audio tracks are available in the player.": "按播放即可睇片，播放器內可選字幕及音軌。", "Automatic subtitles": "自動選擇字幕", "Image subtitles unsupported": "暫不支援圖片字幕", "Cantonese script": "廣東話台詞", "Mandarin script": "普通話台詞", "English script": "英文台詞"});

Object.assign(zh,{"Pause playback": "暫停播放", "Subtitle size": "字幕大小"});

Object.assign(zh,{"Automatic · translated script": "自動 · 已翻譯台詞", "Translation not ready at this position": "呢個位置嘅翻譯尚未完成"});

Object.assign(zh,{"Manage video list": "管理影片清單", "Select all": "全選", "Select none": "全不選", "Completed only": "只選已完成", "Remove selected from list": "移除所選清單項目", "Selected videos": "已選影片", "Processing · locked": "處理中・已鎖定", "Remove videos from the list. Source videos, exports, recordings and saved work are retained.": "只移出清單；原片、成品、錄音同已存工作會保留。", "Videos removed": "已移出清單", "Saved work and recordings were retained.": "已保留工作同錄音。", "Undo removal": "復原移除", "Detect and recommend models": "偵測並建議模型", "The installed CUDA 12.8 Torch build does not include this older GPU architecture. CPU processing is recommended; VRAM capacity alone is insufficient.": "現用 CUDA 12.8 Torch 不支援呢款舊 GPU 架構，建議用 CPU；單靠顯存容量不足以判定兼容。", "Changes before generation": "生成前確認改動", "dialogue lines": "句對白", "Source analysis and scripts retained": "保留原聲分析同台詞稿", "Source analysis and translation will run again": "會重新分析原聲同翻譯", "Previous recordings and exports are retained.": "保留過往錄音同成品。", "Other tracks retained": "保留其他音軌", "Generation parameters": "生成參數", "Recording coverage": "錄音完成概況", "missing recordings": "句缺少錄音", "review notes": "項覆核提示", "recordings need updating": "項錄音需要更新", "Recording presence is not a pronunciation score. Language concerns remain review notes; automatic repair fills missing or corrupt audio.": "有錄音唔代表發音已驗收。語言疑點留作覆核提示；自動修復只補缺聲或損壞錄音。", "Inspect audio": "檢查音訊", "Audio inspection": "音訊檢查", "Source boundaries": "原聲分句", "Compare the original mix, separated voice and generated take. Drag the time controls to audition a precise interval.": "比較原片混音、分離人聲同配音；調整起訖時間試聽指定範圍。", "Generated take": "生成錄音", "Measured audio waveform": "實測音訊波形", "Loading measured waveforms…": "正在讀取實測波形…", "No audio evidence is available for this dialogue yet.": "呢句暫時未有可用錄音。", "Choose a valid interval within this waveform.": "請選擇波形範圍內有效嘅起訖時間。", "Adjust subtitle timing": "調整字幕時間", "Subtitle timing": "字幕時間", "Adjust external subtitle timing without changing the original file. Original speech remains the timing authority.": "調整外掛字幕時間，原檔會保留。對白時間仍以原聲為準。", "Correction method": "校正方法", "Constant offset": "整體時間偏移", "Two-point drift correction": "兩點時間漂移校正", "Offset in seconds · positive delays subtitles": "偏移秒數・正數代表延遲字幕", "First subtitle time": "第一個字幕時間", "First matching video time": "第一個對應影片時間", "Second subtitle time": "第二個字幕時間", "Second matching video time": "第二個對應影片時間", "Preview timing adjustment": "預覽時間調整", "Apply subtitle timing": "套用字幕時間", "subtitles": "段字幕", "Subtitle timing updated. The original file was retained.": "已更新字幕時間，原檔已保留。", "Suggestions use measured source word times and pauses. No timings are invented from subtitle character counts. Review the proposed text before changing the draft.": "建議根據實測原聲字音時間同停頓，唔會按字幕字數估時間；修改草稿前請確認文字。", "Split dialogue": "分開對白", "Merge adjacent dialogue": "合併相鄰對白", "measured pause": "實測停頓", "Review proposed change": "檢視修改建議", "No safe boundary suggestions. Existing analysis may not contain reliable word times.": "暫時未有可靠分句建議；現有分析可能未有可信字音時間。", "Before split": "前半句", "After split": "後半句", "Apply to draft": "套用至草稿", "Only the editable draft changes. Existing exports and recordings are retained. A changed dialogue needs a new take.": "只改編輯草稿，保留成品同舊錄音；改過嘅對白需要重新生成。", "Confirm this video’s source language before starting it.": "請確認呢條影片嘅原聲語言，再開始轉換。"});

Object.assign(zh,{"Compatible runtime": "相容執行環境", "Inference check required": "需要實際運算檢查", "This GPU architecture is not covered by the pinned CUDA runtimes. CPU processing is available.": "目前 CUDA 套件未涵蓋呢款 GPU 架構，可以使用 CPU。", "This Radeon is outside the pinned Windows ROCm support list. CPU processing is available.": "呢款 Radeon 未列入現用 Windows ROCm 支援名單，可以使用 CPU。"});

Object.assign(zh,{"Source timing review": "原聲分段覆核", "Suspicious source fragments were checked locally. Confirm unresolved source speech before regenerating; OCR never supplies the speech clock.": "已局部覆聽可疑原聲碎段；未確認位置請先比較原聲，OCR 唔會決定發聲時間。", "Subtitle allocation review": "字幕內容配對覆核", "Some screen captions span several spoken turns. Compare the original speech and per-line caption candidates; candidate matches are not a quality pass.": "部分畫面字幕跨越幾段原聲；請比較原聲同每句字幕候選，候選配對唔代表品質已通過。"});

Object.assign(zh,{"Reset state": "重設狀態", "Return this video to a newly added state. The next conversion uses current production defaults; previous outputs and recordings remain on disk.": "將影片回復新加入狀態；下次使用目前製作預設重新開始，舊成品及錄音檔保留。", "Clear this video’s saved progress, draft, references, subtitle choices and recording links from the queue item.": "清除此影片清單項目嘅保存進度、草稿、參考、字幕選擇及錄音連結。", "The source video, previous exports, recordings and installed models are kept. Production defaults and other videos are unchanged. No conversion starts automatically.": "原影片、舊成品、錄音及已安裝模型會保留。製作預設及其他影片不變，亦唔會自動開始轉換。", "Pause processing before resetting a video.": "請先暫停處理，再重設影片狀態。", "The video state changed. Review the reset again.": "影片狀態已有變，請重新確認重設。", "Video state reset. Ready with current production defaults.": "已重設影片狀態，下次使用目前製作預設。", "Adding videos…": "正在加入影片…", "Loading video…": "正在載入影片…"});

Object.assign(zh,{"Confirm reset state": "確認重設狀態", "Confirm reset": "確認重設", "Preparing reset confirmation…": "正在準備重設確認…", "Resetting video state…": "正在重設影片狀態…", "Review reset again": "重新確認重設", "This video is no longer in the list. Open the menu again.": "呢條影片已不在清單，請重新開啟選單。", "The reset target changed. Open the menu again.": "重設目標有變，請重新開啟選單。", "The reset confirmation expired. Review the reset again.": "重設確認已失效，請重新確認。", "Unable to confirm reset. Review the current state before retrying.": "未能確認重設結果，請先檢查目前狀態再重試。", "Video state was reset, but the view could not refresh. Select the video again.": "影片狀態已重設，但畫面未能更新；請再選取呢條影片。", "Confirm or cancel the reset menu before starting a conversion.": "請先確認重設，或者關閉選單，再開始轉換。"});

Object.assign(zh,{"Speech recognition only": "只用語音辨識", "Compare OCR with speech": "OCR 與語音合併比較", "Content source for conversion": "轉換內容來源", "Conversion subtitle source": "轉換使用嘅字幕來源", "Use for conversion": "用於轉換", "Conversion subtitle source saved.": "已儲存轉換字幕來源。", "The player subtitle selector changes playback only.": "播放器嘅字幕選擇只影響播放。", "Selected subtitles provide the dialogue meaning. Audio recognition provides speech timing. Without subtitles, use speech recognition. OCR compares both sources and is opt-in.": "已選字幕決定對白意思，語音辨識提供發聲時間；冇字幕先用語音稿。OCR 需另外選擇並合併比較。"});

Object.assign(zh,{"Source subtitle read — dubbing not generated": "已讀入原字幕；此段未生成配音", "Subtitle split needs review": "字幕分段需要覆核", "Subtitle allocation could not be confirmed. The original audio is retained. Restart translation with the updated workflow; a voice-only update keeps the old empty script.": "未能確認字幕屬於邊段原聲，已保留原音。請用更新流程重新翻譯；只更新配音會保留舊空白稿。", "The full subtitle was retained once at its main speech interval. Check the timing and speaker before accepting.": "完整字幕已保留喺主要原聲時段，請先核對時間同講者。"});

Object.assign(zh,{"Content priority workflow": "內容優先流程", "Use preference defaults": "跟隨偏好設定", "Speech > subtitles": "語音 > 字幕", "Subtitles > speech": "字幕 > 語音", "Speech > OCR": "語音 > OCR", "OCR > speech": "OCR > 語音", "Default content priority": "預設內容優先流程", "When text subtitles are available": "有內置／外掛文字字幕", "Without text subtitles": "冇可用文字字幕", "The first source determines meaning; the second assists. OCR paths apply only without usable embedded or external text subtitles. Speech timing always follows the original audio.": "前者決定內容意思，後者輔助。OCR 路徑只喺冇可用內置／外掛文字字幕時使用；發聲時間一律跟原音。", "Basic mode uses these defaults automatically. Expert mode can override the workflow for new conversions. Saved jobs keep their frozen settings.": "一般模式自動使用呢兩個預設；專家模式可為新轉換選其他流程。已保存工作沿用凍結設定。"});

Object.assign(zh,{"Content priority follows the selected workflow. Basic mode uses preference defaults; Expert mode can choose a workflow. OCR is used only without usable text subtitles. Speech timing always follows the original audio.": "內容優先權跟所選流程：一般模式用偏好設定預設，專家模式可另選。OCR 只喺冇可用文字字幕時使用；發聲時間一律跟原音。"});

// Desktop work modes: frozen for new jobs only.
Object.assign(zh,{"Work mode": "工作模式", "Performance": "效能", "Quality": "品質", "One draft and basic audio recovery; skip voice listening and timing rewrites.": "一輪初稿及基本補聲；略過配音覆聽同縮稿重配。", "Listen to generated voices and apply bounded local repairs; frame analysis is optional.": "覆聽配音，有限度修復個別問題；畫面分析另行選擇。", "Keep audible first takes; repair missing audio and measured overruns, then finish with fallback.": "保留首輪有聲錄音；只補缺聲及實測超時，必要時用後備完成輸出。", "Full AI review (including frame analysis)": "完整 AI 覆核（包括畫面分析）", "Off by default. Adds deeper source and visual character analysis and can take much longer.": "預設關閉。額外分析原聲及角色畫面，可能大幅增加處理時間。"});

Object.assign(zh,{"Use an installed system voice if AI fallback fails": "AI 後備失敗時使用已安裝系統聲線", "Uses only voices already installed for the target language; no downloads. Voice character may differ. Turn off to use original audio as the final fallback.": "只使用已安裝而且符合目標語言嘅聲線，唔會下載；音色可能不同。關閉後以原音作最後後備。", "Confirmed defects trigger bounded fallback. Uncertain recordings remain labelled for listening.": "確認錯內容先有限補救；未確認錄音保留提示供試聽。"});

Object.assign(zh,{"One first take; no content listening or shortening. Recovery allowance: 60 seconds.": "首錄一次，唔覆聽內容或縮稿；全片修復預算 60 秒。", "Keep usable first takes; bounded listening and fallback. Recovery allowance: 180 seconds.": "保留可用首錄，有限覆聽及後備；全片修復預算 180 秒。", "Up to three initial attempts; bounded listening and timing repair. Recovery allowance: 600 seconds.": "首次最多三次，有限覆聽及對時修復；全片修復預算 600 秒。"});

Object.assign(zh,{"Automatic processing": "自動處理", "Full AI review": "完整 AI 覆核", "Detect openings and endings": "偵測片頭／片尾", "Translate dialogue in OP / ED": "翻譯 OP／ED 中嘅對白", "Try another installed voice model": "嘗試其他已安裝配音模型", "Installed system voice fallback": "已安裝系統聲線後備", "Voice fallback options": "配音後備設定", "Full AI review adds slow frame analysis. System fallback uses installed target-language voices; the voice may differ.": "完整 AI 覆核會額外分析畫面，較慢。系統後備只用已安裝目標語聲線，音色可能不同。", "These settings apply to new work. Paused conversions keep their saved settings.": "設定套用未開始嘅工作；已暫停轉換沿用原本已儲存嘅設定。"});

Object.assign(zh,{"One first take kept; only fully silent takes retry, at most twice, with no alternate or system voice substitution. Repair time adapts to measured work, capped at 5 minutes.": "首錄一次並保留；只有完全冇聲先補錄，最多兩次，唔改用後備或系統聲線；按實測工作量分配補聲時間，上限 5 分鐘。", "Keep fitting first takes. One measured timing rewrite; repair first, then optional suspect listening. Repair cap: 15 minutes; listening: 1 minute.": "保留合時首錄；實測過長可縮稿重配一次。先補聲，再局部覆聽；修復上限 15 分鐘，覆聽另限 1 分鐘。", "Up to three initial attempts and two measured timing repairs. Repair first, then broader listening. Repair cap: 30 minutes; listening: 3 minutes.": "首次最多三次，實測對時最多兩次。先補聲，再較全面覆聽；修復上限 30 分鐘，覆聽另限 3 分鐘。"});

Object.assign(zh,{"Selected location unavailable. Debug report saved to:": "所選位置無法儲存，偵錯記錄已儲存至："});

// The preview panel states which content-priority flow the frozen request actually uses.
Object.assign(zh,{"Manual Expert choice":"專家模式手動選擇"});

// Review: the separated voice recorded behind each saved recording.
Object.assign(zh,{"Used a different separated voice than the first recording of this line.": "採用了同呢句首次錄音唔同嘅分離聲音。"});

// Source language dialog: state why the confirmation appeared, and what a failed listen means.
Object.assign(zh,{"You turned off auto-approve, so this app asks you to confirm the language before it starts.":"你關咗「自動接納偵測到的原聲語言」，所以開始之前要你自己確認語言。","The selected voice model cannot read this source language. Choose another language, or choose a voice model that supports it.":"所選配音模型讀唔通呢種原聲語言。請轉用另一種語言，或者揀支持呢種語言嘅配音模型。","This app could not listen to the audio on this computer, so it asks you to confirm the language itself.":"呢部電腦未能聆聽音訊，所以要你自己確認原聲語言。","No source language was found, so choose the language that is spoken in this video.":"偵測唔到原聲語言，請選擇呢條影片實際使用嘅語言。","Speech recognition did not run on this computer, so the language label inside the file was used. Install the speech model in Model centre, then check the language again.":"語音辨識未能喺呢部電腦運行，所以用咗檔案內嘅語言標籤。請喺模型中心安裝語音模型，再重新核對語言。"});

// Preview notice: name the evidence the app actually had before it used Japanese.
Object.assign(zh,{"Speech recognition could not run on this computer, so this app used Japanese. Install the speech model in Model centre, then check the language again.":"呢部電腦未能進行語音辨識，所以呢次用日文處理。請喺模型中心安裝語音模型，再重新核對語言。","Speech recognition could not confirm the spoken language, so it uses Japanese for timing. The dialogue words come from the subtitles inside this file.":"語音辨識未能確定原片講緊嘅語言，所以時間定位繼續用日文。對白文字取自呢個檔案入面嘅字幕。"});

// Switch groups in the Production settings panel name the block, not each row.
Object.assign(zh,{"Scope": "處理範圍", "Content priority": "內容優先次序", "Subtitles": "字幕", "OP / ED treatment": "片頭／片尾處理", "Voice and dubbing": "聲音與配音", "Models and output": "模型與輸出", "AI review": "AI 覆核"});

Object.assign(zh,{"Reuse source analysis. A new dubbing language translates the original text again.":"沿用原聲分析；更改配音語言會由原文重新翻譯。","Source analysis retained; translate the original text again":"沿用原聲分析，並由原文重新翻譯"});
