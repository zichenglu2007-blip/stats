# ============================================================
# 研究問題：男性和女性自評的 AI 使用能力是否不同？
# 方法：獨立樣本 t 檢定（Student，與 JASP 預設相同）
# 資料只在自己的電腦讀取；程式只印出彙整結果，不會印出任何一筆作答
# ============================================================

# ---- 1. 填入 JASP 的結果（第一次執行可以先不填，保留 NA）----
jasp <- c(
  n_male      = 305,
  n_female    = 345,
  mean_male   = 2.8959,
  mean_female = 2.8167,
  sd_male     = 0.5249,
  sd_female   = 0.5271,
  t           = 1.9163,
  df          = 648,
  p           = 0.0558,
  cohens_d    = 0.1506
)

# ---- 2. 選擇資料檔（會跳出視窗，選 .csv 或 .sav）----
path <- file.choose()

if (grepl("\\.csv$", path, ignore.case = TRUE)) {
  data <- read.csv(path)
} else if (grepl("\\.sav$", path, ignore.case = TRUE)) {
  if (!requireNamespace("haven", quietly = TRUE)) install.packages("haven")
  data <- as.data.frame(haven::read_sav(path))
} else {
  stop("請選擇 .csv 或 .sav 檔。")
}

# 去掉欄位名稱前面可能出現的隱藏字元
names(data) <- sub("^.*(q[0-9]{4})", "\\1", names(data))

# ---- 3. 檢查欄位和編碼 ----
items  <- c("q0031_0001", "q0031_0003", "q0031_0004", "q0031_0005")
needed <- c("q0002", items)

not_found <- setdiff(needed, names(data))
if (length(not_found) > 0) {
  stop("找不到這些欄位：", paste(not_found, collapse = ", "))
}

d <- data.frame(lapply(data[needed], function(x) as.numeric(as.character(x))))

bad_gender <- sum(!(d$q0002 %in% 1:2))
bad_items  <- sum(!(unlist(d[items]) %in% 1:4))
cat("性別不是 1 或 2 的筆數：", bad_gender, "\n")
cat("能力題不是 1 到 4 的答案數：", bad_items, "\n")
if (bad_gender + bad_items > 0) {
  stop("資料中有空白或編碼以外的數值，請先確認，再繼續分析。")
}

# ---- 4. 計算 AI 能力（4 題平均）----
d$ability <- rowMeans(d[items])
d$gender  <- factor(d$q0002, levels = c(1, 2), labels = c("male", "female"))

# ---- 5. 描述統計 ----
n <- tapply(d$ability, d$gender, length)
m <- tapply(d$ability, d$gender, mean)
s <- tapply(d$ability, d$gender, sd)

cat("\n【描述統計】\n")
print(round(data.frame(N = n, Mean = m, SD = s), 3))

# ---- 6. 變異數同質性檢定（Levene，以平均數為中心）----
d$abs_dev <- abs(d$ability - ave(d$ability, d$gender))
lev <- anova(lm(abs_dev ~ gender, data = d))
cat("\n【Levene 檢定】F =", round(lev[1, "F value"], 3),
    ", p =", round(lev[1, "Pr(>F)"], 3), "\n")

# ---- 7. t 檢定 ----
student <- t.test(ability ~ gender, data = d, var.equal = TRUE)
welch   <- t.test(ability ~ gender, data = d, var.equal = FALSE)

cat("\n【Student t 檢定：主要結果】\n")
print(student)
cat("【Welch t 檢定：Levene 顯著時參考】\n")
print(welch)

# ---- 8. 效果量 Cohen's d ----
sd_pooled <- sqrt(((n["male"] - 1) * s["male"]^2 +
                   (n["female"] - 1) * s["female"]^2) / (sum(n) - 2))
cohens_d <- unname((m["male"] - m["female"]) / sd_pooled)
cat("Cohen's d =", round(cohens_d, 3), "\n")

# ---- 9. 比較 JASP 和 R ----
r_result <- c(n["male"], n["female"], m["male"], m["female"],
              s["male"], s["female"], student$statistic,
              student$parameter, student$p.value, cohens_d)

compare <- data.frame(
  JASP = unname(jasp),
  R    = round(unname(r_result), 3),
  row.names = names(jasp)
)
compare$difference <- round(compare$JASP - compare$R, 3)
compare$result <- ifelse(is.na(compare$JASP), "not filled",
                  ifelse(abs(compare$JASP - unname(r_result)) <= 0.001,
                         "match", "CHECK"))

cat("\n【JASP 與 R 比較】\n")
print(compare)
