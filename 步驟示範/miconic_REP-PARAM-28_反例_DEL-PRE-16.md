# 正例的每一步：miconic／REP-PARAM#28

正例的意思：計畫在**正確** Domain 上能走完，在**錯誤** Domain 上卡住。

## 步驟 1：讀正確 Domain（pddl_mini.load_domain）

檔案：`sources/miconic/domain.pddl`。共 4 個動作、8 個 predicate。

predicate 和每個位置的型別：`origin`('object', 'object')、`floor`('object',)、`passenger`('object',)、`destin`('object', 'object')、`above`('object', 'object')、`boarded`('object',)、`served`('object',)、`lift-at`('object',)

**動作 `board`**　參數：`?f`（型別 object）、`?p`（型別 object）

- 前提（一個 Section，has_and=True，共 4 條）：
  - 第 1 條 `(floor ?f)`
  - 第 2 條 `(passenger ?p)`
  - 第 3 條 `(lift-at ?f)`
  - 第 4 條 `(origin ?p ?f)`
- 效果（一個 Section，has_and=False，共 1 條）：
  - 第 1 條 `(boarded ?p)`（新增效果）

**動作 `depart`**　參數：`?f`（型別 object）、`?p`（型別 object）

- 前提（一個 Section，has_and=True，共 5 條）：
  - 第 1 條 `(floor ?f)`
  - 第 2 條 `(passenger ?p)`
  - 第 3 條 `(lift-at ?f)`
  - 第 4 條 `(destin ?p ?f)`
  - 第 5 條 `(boarded ?p)`
- 效果（一個 Section，has_and=True，共 2 條）：
  - 第 1 條 `(not (boarded ?p))`（刪除效果）
  - 第 2 條 `(served ?p)`（新增效果）

**動作 `up`**　參數：`?f1`（型別 object）、`?f2`（型別 object）

- 前提（一個 Section，has_and=True，共 4 條）：
  - 第 1 條 `(floor ?f1)`
  - 第 2 條 `(floor ?f2)`
  - 第 3 條 `(lift-at ?f1)`
  - 第 4 條 `(above ?f1 ?f2)`
- 效果（一個 Section，has_and=True，共 2 條）：
  - 第 1 條 `(lift-at ?f2)`（新增效果）
  - 第 2 條 `(not (lift-at ?f1))`（刪除效果）

**動作 `down`**　參數：`?f1`（型別 object）、`?f2`（型別 object）

- 前提（一個 Section，has_and=True，共 4 條）：
  - 第 1 條 `(floor ?f1)`
  - 第 2 條 `(floor ?f2)`
  - 第 3 條 `(lift-at ?f1)`
  - 第 4 條 `(above ?f2 ?f1)`
- 效果（一個 Section，has_and=True，共 2 條）：
  - 第 1 條 `(lift-at ?f2)`（新增效果）
  - 第 2 條 `(not (lift-at ?f1))`（刪除效果）

## 步驟 2：讀參考計畫（inject_faults.load_pool）

共 150 條參考計畫，都是 Fast Downward 在正確 Domain 上解出來的。排序固定（先訓練題、再測試題，題號由小到大），之後挑計畫就照這個順序取最前面的。

| 順序 | 計畫編號 | 步數 | 在正確 Domain 上 |
|---|---|---|---|
| 1 | test_s1-0 | 4 | 成功 |
| 2 | test_s1-1 | 3 | 成功 |
| 3 | test_s1-2 | 4 | 成功 |
| 4 | test_s1-3 | 4 | 成功 |
| 5 | test_s1-4 | 4 | 成功 |
| 6 | test_s2-0 | 8 | 成功 |
| 7 | test_s2-1 | 8 | 成功 |
| 8 | test_s2-2 | 8 | 成功 |
| 9 | test_s2-3 | 7 | 成功 |
| 10 | test_s2-4 | 8 | 成功 |
| … | 其餘 140 條 |  | 全部成功 |

## 步驟 3：列出所有改法（mutation_operators.all_mutations）

9 種錯誤套到每個動作上，共列出 329 個改法。每個改法只改一條條件。

| 錯誤種類 | 個數 | 前 3 個例子 |
|---|---|---|
| DEL-PRE 刪前提 | 17 | `DEL-PRE#1` board :precondition[1] (floor ?f) → 刪除<br>`DEL-PRE#2` board :precondition[2] (passenger ?p) → 刪除<br>`DEL-PRE#3` board :precondition[3] (lift-at ?f) → 刪除 |
| ADD-PRE 多加前提 | 47 | `ADD-PRE#1` board :precondition[5] 新增 → (origin ?f ?p)<br>`ADD-PRE#2` board :precondition[5] 新增 → (floor ?p)<br>`ADD-PRE#3` board :precondition[5] 新增 → (passenger ?f) |
| DEL-ADD 刪新增效果 | 4 | `DEL-ADD#1` board :effect[1] (boarded ?p) → 刪除<br>`DEL-ADD#2` depart :effect[2] (served ?p) → 刪除<br>`DEL-ADD#3` up :effect[1] (lift-at ?f2) → 刪除 |
| ADD-ADD 多加新增效果 | 57 | `ADD-ADD#1` board :effect[2] 新增 → (origin ?f ?p)<br>`ADD-ADD#2` board :effect[2] 新增 → (origin ?p ?f)<br>`ADD-ADD#3` board :effect[2] 新增 → (floor ?f) |
| DEL-DEL 刪刪除效果 | 3 | `DEL-DEL#1` depart :effect[1] (not (boarded ?p)) → 刪除<br>`DEL-DEL#2` up :effect[2] (not (lift-at ?f1)) → 刪除<br>`DEL-DEL#3` down :effect[2] (not (lift-at ?f1)) → 刪除 |
| ADD-DEL 多加刪除效果 | 57 | `ADD-DEL#1` board :effect[2] 新增 → (not (origin ?f ?p))<br>`ADD-DEL#2` board :effect[2] 新增 → (not (origin ?p ?f))<br>`ADD-DEL#3` board :effect[2] 新增 → (not (floor ?f)) |
| REP-PARAM 換參數 | 32 | `REP-PARAM#1` board :precondition[1] (floor ?f) → (floor ?p)（換一個）<br>`REP-PARAM#2` board :precondition[2] (passenger ?p) → (passenger ?f)（換一個）<br>`REP-PARAM#3` board :precondition[3] (lift-at ?f) → (lift-at ?p)（換一個） |
| NEG 條件改成否定 | 24 | `NEG#1` board :precondition[1] (floor ?f) → (not (floor ?f))<br>`NEG#2` board :precondition[2] (passenger ?p) → (not (passenger ?p))<br>`NEG#3` board :precondition[3] (lift-at ?f) → (not (lift-at ?f)) |
| REP-PRED 換 predicate | 88 | `REP-PRED#1` board :precondition[1] (floor ?f) → (passenger ?f)<br>`REP-PRED#2` board :precondition[1] (floor ?f) → (boarded ?f)<br>`REP-PRED#3` board :precondition[1] (floor ?f) → (served ?f) |

## 步驟 4：靜態檢查（mutation_operators.static_check）

不跑計畫，只看改完的文字。通過的個數：DEL-PRE 17/17、ADD-PRE 47/47、DEL-ADD 4/4、ADD-ADD 57/57、DEL-DEL 3/3、ADD-DEL 57/57、REP-PARAM 24/32、NEG 24/24、REP-PRED 76/88

被擋掉的原因：

| 原因 | 個數 | 例子 |
|---|---|---|
| 同一段出現重複的條件 | 14 | `REP-PARAM#17` up :precondition[1] (floor ?f1) → (floor ?f2)（換一個） |
| 效果同時新增和刪除同一條 | 6 | `REP-PARAM#23` up :effect[1] (lift-at ?f2) → (lift-at ?f1)（換一個） |

## 步驟 5：挑出改法 `REP-PARAM#28`，寫成錯誤 Domain（apply_mutation）

- 錯誤種類：REP-PARAM 換參數（對調）
- 改的位置：動作 `down` 的 precondition，第 4 條
- 改法：down :precondition[4] (above ?f2 ?f1) → (above ?f1 ?f2)（對調）
- 靜態檢查：通過

和正確 Domain 的差別（`-` 是原本的，`+` 是改完的）：

```diff
--- 正確 domain.pddl
+++ 錯誤 domain.pddl
@@ -53,7 +53,7 @@
 
 (:action down
   :parameters (?f1 ?f2)
-  :precondition (and (floor ?f1) (floor ?f2) (lift-at ?f1) (above ?f2 ?f1))
+  :precondition (and (floor ?f1) (floor ?f2) (lift-at ?f1) (above ?f1 ?f2))
   :effect (and (lift-at ?f2) (not (lift-at ?f1))))
 )
 
```

## 步驟 6：把每條參考計畫拿到錯誤 Domain 上重播（inject_faults.evaluate）

| 計畫編號 | 步數 | 在錯誤 Domain 上 | 卡在第幾步 | 哪個動作 | 不成立的條件 | 失敗的表現 |
|---|---|---|---|---|---|---|
| test_s1-0 | 4 | **失敗** | 3 | down | (above f1 f0) | 當場失敗 |
| test_s1-1 | 3 | 成功 |  |  |  |  |
| test_s1-2 | 4 | **失敗** | 3 | down | (above f1 f0) | 當場失敗 |
| test_s1-3 | 4 | **失敗** | 3 | down | (above f1 f0) | 當場失敗 |
| test_s1-4 | 4 | **失敗** | 3 | down | (above f1 f0) | 當場失敗 |
| test_s2-0 | 8 | **失敗** | 7 | down | (above f3 f2) | 當場失敗 |
| test_s2-1 | 8 | **失敗** | 4 | down | (above f1 f0) | 當場失敗 |
| test_s2-2 | 8 | **失敗** | 4 | down | (above f2 f0) | 當場失敗 |
| test_s2-3 | 7 | 成功 |  |  |  |  |
| test_s2-4 | 8 | **失敗** | 3 | down | (above f3 f0) | 當場失敗 |
| test_s3-0 | 13 | **失敗** | 5 | down | (above f3 f1) | 當場失敗 |
| test_s3-1 | 12 | **失敗** | 4 | down | (above f4 f1) | 當場失敗 |
| … | 其餘 138 條失敗的沒列出 |  |  |  |  |  |

（成功的計畫全部列出；失敗的只列前 10 條。）

結果：成功 2 條、失敗 148 條。失敗的表現：{'當場失敗': 148}。

（當場失敗＝卡在被改的那個動作的前提；延後失敗＝卡在之後別的步驟；終點失敗＝走完但目標沒達成。）

## 步驟 7：一步一步看（成功和失敗各挑第一條）

### 成功的計畫：test_s1-1（題目 `sources/miconic/problems/test/s1-1.pddl`）

目標：`(served p0)`

#### 在「正確」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f1)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f0)
(passenger p0)
```

**第 1 步：`(board f0 p0)`**　參數代換：?f=f0, ?p=p0

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(origin p0 f0)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 2 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 3 步：`(depart f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(destin p0 f1)`
- 前提 ✓　`(boarded p0)`
- 效果：刪掉 `(boarded p0)`；加入 `(served p0)`
- 狀態實際變化：少了 `(boarded p0)`；多了 `(served p0)`

全部步驟走完，檢查目標：

- 目標 ✓　`(served p0)`

→ **成功：每一步都能做，目標也達成。**

#### 在「錯誤」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f1)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f0)
(passenger p0)
```

**第 1 步：`(board f0 p0)`**　參數代換：?f=f0, ?p=p0

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(origin p0 f0)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 2 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 3 步：`(depart f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(destin p0 f1)`
- 前提 ✓　`(boarded p0)`
- 效果：刪掉 `(boarded p0)`；加入 `(served p0)`
- 狀態實際變化：少了 `(boarded p0)`；多了 `(served p0)`

全部步驟走完，檢查目標：

- 目標 ✓　`(served p0)`

→ **成功：每一步都能做，目標也達成。**

### 失敗的計畫：test_s1-0（題目 `sources/miconic/problems/test/s1-0.pddl`）

目標：`(served p0)`

#### 在「正確」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f0)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f1)
(passenger p0)
```

**第 1 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 2 步：`(board f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(origin p0 f1)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 3 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f1)`；加入 `(lift-at f0)`
- 狀態實際變化：少了 `(lift-at f1)`；多了 `(lift-at f0)`

**第 4 步：`(depart f0 p0)`**　參數代換：?f=f0, ?p=p0

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(destin p0 f0)`
- 前提 ✓　`(boarded p0)`
- 效果：刪掉 `(boarded p0)`；加入 `(served p0)`
- 狀態實際變化：少了 `(boarded p0)`；多了 `(served p0)`

全部步驟走完，檢查目標：

- 目標 ✓　`(served p0)`

→ **成功：每一步都能做，目標也達成。**

#### 在「錯誤」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f0)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f1)
(passenger p0)
```

**第 1 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 2 步：`(board f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(origin p0 f1)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 3 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✗ **不成立**　`(above f1 f0)`

→ **第 3 步的前提不成立，計畫在這裡卡住（失敗）。**

## 步驟 8：合不合格、有沒有被抽中

- 判斷（analyse_domain 的規則）：成功 2 條、失敗 148 條 → **合格**。
- 抽樣：這個改法被抽中，成為案例 **MC-17**（`output/miconic/MC-17/`）。案例裡放的計畫是：S1=test_s1-1、S2=test_s2-3、F1=test_s1-0、F2=test_s1-2（S＝成功、F＝失敗，照步驟 2 的順序取最前面的）。


---

# 反例的每一步：miconic／DEL-PRE#16

反例的意思：計畫在**錯誤** Domain 上能走完，在**正確** Domain 上卡住。

## 步驟 N1：改完的 Domain

- 錯誤種類：DEL-PRE 刪前提
- 改法：down :precondition[3] (lift-at ?f1) → 刪除
- 靜態檢查：通過

```diff
--- 正確 domain.pddl
+++ 錯誤 domain.pddl
@@ -53,7 +53,7 @@
 
 (:action down
   :parameters (?f1 ?f2)
-  :precondition (and (floor ?f1) (floor ?f2) (lift-at ?f1) (above ?f2 ?f1))
+  :precondition (and (floor ?f1) (floor ?f2) (above ?f2 ?f1))
   :effect (and (lift-at ?f2) (not (lift-at ?f1))))
 )
 
```

## 步驟 N2：是不是「保證沒有反例」（provably_no_negative）

結果：**不是，要實際去試**。

## 步驟 N3：用哪些題目

只用正確 Domain 上有解的題目，從檔案最小的開始，最多 6 題：`test/s1-0.pddl`、`test/s1-4.pddl`、`test/s1-1.pddl`、`test/s1-2.pddl`、`test/s1-3.pddl`、`test/s2-1.pddl`

## 步驟 N4：每道題目試著做反例（make_negatives.try_problem）

方法 1：直接在錯誤 Domain 上規劃，拿到正確 Domain 上檢查。
方法 2（方法 1 做不出來才用）：Lin 2025 的做法，把「找反例」改寫成一道規劃題目（make_negatives.compile_negative_task），交給 Fast Downward 解，再還原成真正的動作。

### 題目 `test/s1-0.pddl`

目標：`(served p0)`

#### 方法 1：直接在錯誤 Domain 上規劃

Fast Downward 在錯誤 Domain 上解出的計畫：`(up f0 f1)`、`(board f1 p0)`、`(down f1 f0)`、`(depart f0 p0)`

#### 把它拿到「正確」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f0)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f1)
(passenger p0)
```

**第 1 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 2 步：`(board f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(origin p0 f1)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 3 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f1)`；加入 `(lift-at f0)`
- 狀態實際變化：少了 `(lift-at f1)`；多了 `(lift-at f0)`

**第 4 步：`(depart f0 p0)`**　參數代換：?f=f0, ?p=p0

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(destin p0 f0)`
- 前提 ✓　`(boarded p0)`
- 效果：刪掉 `(boarded p0)`；加入 `(served p0)`
- 狀態實際變化：少了 `(boarded p0)`；多了 `(served p0)`

全部步驟走完，檢查目標：

- 目標 ✓　`(served p0)`

→ **成功：每一步都能做，目標也達成。**

→ 這條計畫在正確 Domain 上也走得完，不是反例。改用方法 2。

#### 方法 2：改寫成規劃題目（Lin 2025）

改寫出來的規劃題目長什麼樣子（只列被改的動作 `down` 的各種版本，和「檢查目標」的動作）

- 每個 predicate 複製成兩份：`--m` 是錯誤 Domain 的狀態、`--c` 是正確 Domain 的狀態。
- `--ok`：兩邊都允許；`--brkK`：錯誤 Domain 允許、正確 Domain 的第 K 條前提不成立（漏洞）；`--aft`：漏洞之後只管錯誤 Domain；`negsearch--goal-…`：兩邊都走完，但正確 Domain 的目標沒達成。

```pddl
(:action down--ok :parameters (?f1 ?f2)
  :precondition (and (floor--m ?f1) (floor--m ?f2) (above--m ?f2 ?f1) (floor--c ?f1) (floor--c ?f2) (lift-at--c ?f1) (above--c ?f2 ?f1) (negsearch-ok))
  :effect (and (lift-at--m ?f2) (not (lift-at--m ?f1)) (lift-at--c ?f2) (not (lift-at--c ?f1))))
(:action down--brk1 :parameters (?f1 ?f2)
  :precondition (and (floor--m ?f1) (floor--m ?f2) (above--m ?f2 ?f1) (not (floor--c ?f1)) (negsearch-ok))
  :effect (and (lift-at--m ?f2) (not (lift-at--m ?f1)) (not (negsearch-ok)) (negsearch-broken) (negsearch-found)))
(:action down--brk2 :parameters (?f1 ?f2)
  :precondition (and (floor--m ?f1) (floor--m ?f2) (above--m ?f2 ?f1) (not (floor--c ?f2)) (negsearch-ok))
  :effect (and (lift-at--m ?f2) (not (lift-at--m ?f1)) (not (negsearch-ok)) (negsearch-broken) (negsearch-found)))
(:action down--brk3 :parameters (?f1 ?f2)
  :precondition (and (floor--m ?f1) (floor--m ?f2) (above--m ?f2 ?f1) (not (lift-at--c ?f1)) (negsearch-ok))
  :effect (and (lift-at--m ?f2) (not (lift-at--m ?f1)) (not (negsearch-ok)) (negsearch-broken) (negsearch-found)))
(:action down--brk4 :parameters (?f1 ?f2)
  :precondition (and (floor--m ?f1) (floor--m ?f2) (above--m ?f2 ?f1) (not (above--c ?f2 ?f1)) (negsearch-ok))
  :effect (and (lift-at--m ?f2) (not (lift-at--m ?f1)) (not (negsearch-ok)) (negsearch-broken) (negsearch-found)))
(:action down--aft :parameters (?f1 ?f2)
  :precondition (and (floor--m ?f1) (floor--m ?f2) (above--m ?f2 ?f1) (negsearch-broken))
  :effect (and (lift-at--m ?f2) (not (lift-at--m ?f1))))
(:action negsearch--goal-served :parameters (?x0)
  :precondition (and (negsearch-isgoal-served ?x0) (not (served--c ?x0)) (negsearch-ok))
  :effect (and (not (negsearch-ok)) (negsearch-found)))
```

Fast Downward 解出的計畫（改寫後的名稱）：`(up--ok f0 f1)`、`(board--ok f1 p0)`、`(down--ok f1 f0)`、`(depart--ok f0 p0)`、`(down--brk3 f1 f0)`

還原成真正的動作：`(up f0 f1)`、`(board f1 p0)`、`(down f1 f0)`、`(depart f0 p0)`、`(down f1 f0)`

在錯誤 Domain 上重播：走得完 ✓。拿到正確 Domain 上檢查：

#### 在「正確」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f0)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f1)
(passenger p0)
```

**第 1 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 2 步：`(board f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(origin p0 f1)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 3 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f1)`；加入 `(lift-at f0)`
- 狀態實際變化：少了 `(lift-at f1)`；多了 `(lift-at f0)`

**第 4 步：`(depart f0 p0)`**　參數代換：?f=f0, ?p=p0

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(destin p0 f0)`
- 前提 ✓　`(boarded p0)`
- 效果：刪掉 `(boarded p0)`；加入 `(served p0)`
- 狀態實際變化：少了 `(boarded p0)`；多了 `(served p0)`

**第 5 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✗ **不成立**　`(lift-at f1)`
- 前提 ✓　`(above f0 f1)`

→ **第 5 步的前提不成立，計畫在這裡卡住（失敗）。**

→ **這就是一條反例：錯誤 Domain 上走得完、正確 Domain 上卡住。**

### 題目 `test/s1-4.pddl`

目標：`(served p0)`

#### 方法 1：直接在錯誤 Domain 上規劃

Fast Downward 在錯誤 Domain 上解出的計畫：`(up f0 f1)`、`(board f1 p0)`、`(down f1 f0)`、`(depart f0 p0)`

#### 把它拿到「正確」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f0)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f1)
(passenger p0)
```

**第 1 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 2 步：`(board f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(origin p0 f1)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 3 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f1)`；加入 `(lift-at f0)`
- 狀態實際變化：少了 `(lift-at f1)`；多了 `(lift-at f0)`

**第 4 步：`(depart f0 p0)`**　參數代換：?f=f0, ?p=p0

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(destin p0 f0)`
- 前提 ✓　`(boarded p0)`
- 效果：刪掉 `(boarded p0)`；加入 `(served p0)`
- 狀態實際變化：少了 `(boarded p0)`；多了 `(served p0)`

全部步驟走完，檢查目標：

- 目標 ✓　`(served p0)`

→ **成功：每一步都能做，目標也達成。**

→ 這條計畫在正確 Domain 上也走得完，不是反例。改用方法 2。

#### 方法 2：改寫成規劃題目（Lin 2025）

Fast Downward 解出的計畫（改寫後的名稱）：`(up--ok f0 f1)`、`(board--ok f1 p0)`、`(down--ok f1 f0)`、`(depart--ok f0 p0)`、`(down--brk3 f1 f0)`

還原成真正的動作：`(up f0 f1)`、`(board f1 p0)`、`(down f1 f0)`、`(depart f0 p0)`、`(down f1 f0)`

在錯誤 Domain 上重播：走得完 ✓。拿到正確 Domain 上檢查：

#### 在「正確」Domain 上

一開始的狀態（:init）：

```
(above f0 f1)
(destin p0 f0)
(floor f0)
(floor f1)
(lift-at f0)
(origin p0 f1)
(passenger p0)
```

**第 1 步：`(up f0 f1)`**　參數代換：?f1=f0, ?f2=f1

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(floor f1)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f0)`；加入 `(lift-at f1)`
- 狀態實際變化：少了 `(lift-at f0)`；多了 `(lift-at f1)`

**第 2 步：`(board f1 p0)`**　參數代換：?f=f1, ?p=p0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(origin p0 f1)`
- 效果：刪掉 （無）；加入 `(boarded p0)`
- 狀態實際變化：少了 （無）；多了 `(boarded p0)`

**第 3 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✓　`(lift-at f1)`
- 前提 ✓　`(above f0 f1)`
- 效果：刪掉 `(lift-at f1)`；加入 `(lift-at f0)`
- 狀態實際變化：少了 `(lift-at f1)`；多了 `(lift-at f0)`

**第 4 步：`(depart f0 p0)`**　參數代換：?f=f0, ?p=p0

- 前提 ✓　`(floor f0)`
- 前提 ✓　`(passenger p0)`
- 前提 ✓　`(lift-at f0)`
- 前提 ✓　`(destin p0 f0)`
- 前提 ✓　`(boarded p0)`
- 效果：刪掉 `(boarded p0)`；加入 `(served p0)`
- 狀態實際變化：少了 `(boarded p0)`；多了 `(served p0)`

**第 5 步：`(down f1 f0)`**　參數代換：?f1=f1, ?f2=f0

- 前提 ✓　`(floor f1)`
- 前提 ✓　`(floor f0)`
- 前提 ✗ **不成立**　`(lift-at f1)`
- 前提 ✓　`(above f0 f1)`

→ **第 5 步的前提不成立，計畫在這裡卡住（失敗）。**

→ **這就是一條反例：錯誤 Domain 上走得完、正確 Domain 上卡住。**

## 結果

做出 2 條反例（需要 2 條）→ **成為一個反例案例**。

