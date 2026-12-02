---
name: elderly-education-multimodal-material-showapi
description: 为老年大学学员生成多模态教学资源包，包含适老化教学步骤设计、1:1教学配图、TTS语音讲解（wav）与图文语义一致性质量校验；支持智能手机使用、书法、中医养生、国画、太极、电子琴、摄影、声乐、舞蹈、家常烹饪、象棋、实用英语共12门课程；适用于老年大学备课、适老化教材制作、子女为长辈制作手机操作图文/语音教程、提升老年人数字技能教学效率等场景
dependency:
  python: []
---

# 老年大学多模态教材生成

## 任务目标
- 为老年大学学员一键生成完整的多模态教学资源包：教学步骤 + 教学配图 + TTS语音讲解 + 质量报告 + 教学指南
- 具备意图深度解析、适老化教学步骤设计、教学配图生成、TTS音频生成、图文语义一致性校验、教学资源包整合能力
- 触发场景：老年大学备课、适老化教材制作、家庭辅导长辈学用智能手机、12门老年课程（书法、中医养生、国画、太极等）教学资源批量生产

## 能力组成

### 能力流程描述
本技能采用「意图解析 → 并行设计 → 批量生成 → 轮询等待 → 质量校验 → 资源整合」六阶段流水线，全流程自动执行：

1. **意图深度解析**：接收课程名称（必填）、课程内知识点（选填，为空由系统推荐）、教学步骤数（1-3，选填，为空自动推断）、学员特征补充（选填）四项输入，解析输出课程画像、学员画像、教学上下文、成功标准、UI保真要求、推荐知识点等结构化意图数据。

2. **并行设计阶段**（基于第1步结构化意图，三个模块协同执行）：
   - **教学步骤设计**：结合课程画像与学员画像，设计1-3个适老化教学步骤；
   - **配图提示词生成**：依据UI保真要求与步骤设计，为每个教学步骤生成专属配图提示词；
   - **教学文案生成**：基于学员画像与教学语境，按"亲切像家人"的语气偏好，生成各步骤的屏幕显示文本与TTS讲解脚本。

3. **批量生成阶段**：遍历全部配图提示词批量生成1:1教学配图；遍历全部讲解脚本批量生成TTS音频（wav格式、音色tongtong、语速0.8，节奏放缓适合老年学员收听）。

4. **轮询等待阶段**：分别轮询图片与音频生成任务状态（超时600秒、间隔5秒），直至全部生成成功，收集最终素材URL。

5. **图文语义一致性校验**：分析教学配图与教学文案的语义一致性，识别图片中的UI元素、对比图文内容是否匹配、评估UI准确性，输出对齐评分与修正建议（重点保障"智能手机使用"课程的UI准确性）。

6. **教学资源包整合**：将课程信息、各步骤图文音素材、教学指南与质量报告整合为完整资源包，输出 resource_package、quality_report、teaching_guide、alignment_results、total_steps 五类结果。

数据流转：用户输入经意图解析形成结构化上下文，同时驱动三个设计模块；设计结果分别流入图片链路（提示词→配图→轮询）与音频链路（脚本→TTS→轮询）；素材URL、校验结果与步骤设计最终汇聚至资源包整合节点。用户仅需在「提交需求」与「轮询查看结果」两个节点参与，其余环节由技能自动完成。

### 技能能力组成流程图
![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a4db67d3c51f28b7e010bdc/snapshot/flow_chart/f0dd5ed924.jpg?t=1783481607)

```mermaid
flowchart TD
    A["用户输入: course课程(必填)<br/>knowledge_point知识点(选填)<br/>steps_count步骤数1-3(选填)<br/>learner_profile_hint学员特征(选填)"] --> B["意图深度解析"]
    B --> C["教学步骤设计"]
    B --> D["配图提示词生成"]
    B --> E["教学文案生成: 亲切像家人"]
    C --> D
    C --> E
    D --> F["foreach: 批量生成教学配图 1:1"]
    E --> G["foreach: 批量生成TTS音频<br/>wav / 音色tongtong / 语速0.8"]
    F --> H["轮询图片生成状态<br/>超时600s / 间隔5s"]
    G --> I["轮询音频生成状态<br/>超时600s / 间隔5s"]
    H --> J["图文语义一致性校验"]
    C --> J
    E --> J
    J --> K["教学资源包整合"]
    K --> L["resource_package 教学资源包"]
    K --> M["quality_report 质量评估报告"]
    K --> N["teaching_guide 教学使用指南"]
    K --> O["alignment_results 图文一致性校验结果"]
    K --> P["total_steps 教学步骤数"]
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
  - 代码中优先通过环境变量 `SHOWAPI_APP_KEY` 读取，未设置时则交互式输入
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a4db67d3c51f28b7e010bdc"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现教学配图、TTS音频（语音讲解）等内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   确认课程名称（必填，12门课程之一：智能手机使用、书法、中医养生、国画、太极、电子琴、摄影、声乐、舞蹈、家常烹饪、象棋、实用英语）、课程内具体知识点（选填，为空由系统推荐）、教学步骤数（选填，1-3，为空自动推断）、学员特征补充描述（选填）。

2. **异步提交生成任务**
   调用脚本异步执行教学资源包生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --course "智能手机使用" --knowledge-point "微信自动续费项目解绑" --steps-count 3 --learner-profile-hint "城市退休职工，有基础触屏经验" --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成。任务内含图片与音频生成及轮询等待环节（内置超时600秒/间隔5秒），整体耗时可能较长。

5. **结果解析与落地应用**
   提取 resource_package.resources 中各步骤的 title、display_text、script_text、image_url、audio_url，结合 quality_report 各项评分与 issues/improvements 建议优化素材，参考 teaching_guide 的课堂准备、节奏建议与差异化教学方案落地授课。

6. **生成html页面**
   生成一个简单的html页面来融合返回的主要信息，特别是教学配图和TTS音频（可嵌入 `<img>` 与 `<audio>` 控件），便于直接预览与分发。

## 使用示例
### 示例1：智能手机课程教学资源包
- 输入：为老年学员生成"微信自动续费项目解绑"教学资源包
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：3个适老化教学步骤+逐步配图+亲切语气的TTS语音讲解+图文一致性校验+教学指南
- 配置要点：course=智能手机使用，knowledge_point=微信自动续费项目解绑，steps_count=3，可补充 learner_profile_hint

### 示例2：书法课程教学资源
- 输入：为书法零基础学员生成入门教学资源包
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：适老化书法教学步骤、示范配图与语音讲解
- 配置要点：course=书法，知识点可留空由系统推荐，learner_profile_hint 可填"零基础老年学员"

### 示例3：家常烹饪课程教学资源
- 输入：为一道家常菜制作图文声并茂的教学材料
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：分步烹饪图文+语音讲解+质量报告的完整资源包
- 配置要点：course=家常烹饪，steps_count 建议2-3，learner_profile_hint 可描述厨具与口味习惯

## 生成效果示例
### 描述
技能运行完成后，输出一份完整的多模态教学资源包，典型输出结构如下：
- **resource_package（完整教学资源包）**：包含 package_id（资源包ID）、package_version（版本号）、course_info（课程信息：课程名称、知识点、学员画像等）、resources（教学资源列表：每个元素对应一个教学步骤，含 step_id 步骤编号、title 步骤标题、display_text 屏幕显示文本、script_text TTS讲解脚本、image_url 1:1教学配图、audio_url wav语音讲解）、teaching_guide（教学指南）、quality_report（质量报告）、delivery_formats（交付格式选项）
- **quality_report（质量评估报告）**：包含 overall_score 综合评分、image_quality 图片质量、audio_quality 音频质量、text_quality 文本质量、alignment_quality 图文一致性，以及 issues 发现问题、improvements 改进建议
- **teaching_guide（教学使用指南）**：包含课堂准备、节奏建议和差异化教学方案
- **alignment_results（图文一致性校验结果）**：配图与文案的语义对齐评分和修正建议
- **total_steps（教学步骤数）**：实际生成的教学步骤数量（1-3）

可视化建议：以图文卡片逐页呈现每个教学步骤（配图+显示文本），并嵌入音频播放控件试听讲解，附质量评分总览，整体形成"翻页式"适老化教学课件。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

以下为该技能真实运行生成的教学效果示例图：

![生成效果示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a4db67d3c51f28b7e010bdc/snapshot/caseImgs/5f153d0cfa.png?t=1783481436)

![生成效果示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a4db67d3c51f28b7e010bdc/snapshot/caseImgs/f4fade9f8e.png?t=1783481437)

![生成效果示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a4db67d3c51f28b7e010bdc/snapshot/caseImgs/c973589976.png?t=1783481438)

接口返回的 JSON 数据实际形态示例：

```json
{
  "showapi_res_body": {
    "resource_package": {
      "package_id": "pkg_6a4db67d_demo",
      "package_version": "v1.0",
      "course_info": {
        "course": "智能手机使用",
        "knowledge_point": "微信自动续费项目解绑",
        "learner_persona": "城市退休职工，有基础触屏经验"
      },
      "resources": [
        {
          "step_id": 1,
          "title": "打开微信，进入『我』页面",
          "display_text": "第一步：打开微信，点击右下角【我】",
          "script_text": "叔叔阿姨别着急，咱们先打开微信，看到右下角有个【我】了吗？轻轻点一下它。",
          "image_url": "https://oss.showapi.com/.../step_1.png",
          "audio_url": "https://oss.showapi.com/.../step_1.wav"
        },
        {
          "step_id": 2,
          "title": "进入支付管理页面",
          "display_text": "第二步：点击【服务】，再点击右上角【钱包】",
          "script_text": "接下来咱们点【服务】，再找右上角的【钱包】，点进去就能管理扣费项目啦。",
          "image_url": "https://oss.showapi.com/.../step_2.png",
          "audio_url": "https://oss.showapi.com/.../step_2.wav"
        },
        {
          "step_id": 3,
          "title": "解绑自动续费项目",
          "display_text": "第三步：点击【支付设置】-【自动续费】，选择项目关闭",
          "script_text": "最后一步，点【支付设置】里的【自动续费】，找到想取消的项目，点一下关闭就成功了。",
          "image_url": "https://oss.showapi.com/.../step_3.png",
          "audio_url": "https://oss.showapi.com/.../step_3.wav"
        }
      ],
      "teaching_guide": {
        "课堂准备": "提前确认学员手机已安装微信并可正常登录",
        "节奏建议": "每步演示后暂停，等待学员跟做完成再继续",
        "差异化教学方案": "对触屏不熟练的学员，可由家属协助完成第一步"
      },
      "quality_report": {
        "overall_score": 0.94
      },
      "delivery_formats": ["image", "audio", "text"]
    },
    "quality_report": {
      "overall_score": 0.94,
      "image_quality": 0.95,
      "audio_quality": 0.95,
      "text_quality": 0.94,
      "alignment_quality": 0.93,
      "issues": [],
      "improvements": ["建议第2步配图放大【钱包】按钮区域，便于老年学员识别"]
    },
    "teaching_guide": {
      "课堂准备": "提前确认学员手机已安装微信并可正常登录",
      "节奏建议": "每步演示后暂停，等待学员跟做完成再继续",
      "差异化教学方案": "对触屏不熟练的学员，可由家属协助完成第一步"
    },
    "alignment_results": {
      "alignment_results": [
        {"step_id": 1, "alignment_score": 0.95, "ui_elements": ["我", "服务", "钱包"], "suggestion": "图文一致，无需修改"}
      ]
    },
    "total_steps": 3
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交教学资源包生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 入参说明
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| course | string | 是 | - | 课程名称，12门可选：智能手机使用、书法、中医养生、国画、太极、电子琴、摄影、声乐、舞蹈、家常烹饪、象棋、实用英语 |
| knowledge_point | string | 否 | "" | 课程内具体知识点，为空则由系统推荐，示例：微信自动续费项目解绑 |
| steps_count | integer | 否 | 0（自动推断） | 教学步骤数（1-3），为空则自动推断，最多3步 |
| learner_profile_hint | string | 否 | "" | 学员特征补充描述，示例：城市退休职工，有基础触屏经验 |

## 出参说明
| 字段名 | 类型 | 说明 |
| --- | --- | --- |
| resource_package | object | 完整教学资源包，包含课程信息、教学素材（每步：标题/显示文本/讲解脚本/配图URL/音频URL）、教学指南和质量报告 |
| quality_report | object | 质量评估报告，含 overall_score/image_quality/audio_quality/text_quality/alignment_quality 各维度评分及 issues/improvements |
| teaching_guide | object | 教学使用指南，包含课堂准备、节奏建议和差异化教学方案 |
| alignment_results | object | 图文一致性校验结果，包含评分和修正建议 |
| total_steps | integer | 实际生成的教学步骤数量（1-3） |

## 异常说明
| 异常场景 | 触发条件 | 处理建议 |
| --- | --- | --- |
| AppKey缺失/为空 | 未设置环境变量 SHOWAPI_APP_KEY 且未输入有效凭证 | 按「前置准备-鉴权配置」通过手机验证获取 AppKey 后重试 |
| 课程名无效 | course 不在12门可选课程内 | 换用12门课程之一的准确名称重新提交 |
| steps_count越界 | steps_count 不在1-3范围 | 调整为1-3之间的整数，或留空由系统自动推断 |
| task_id无效 | 查询时传入空值或错误task_id | 使用 execute_task.py 提交任务时返回的 task_id 原值查询 |
| 生成超时 | 图片/音频轮询超过600秒未成功 | 稍后重新发起任务；若持续失败请联系平台支持 |
| HTTP/API错误 | 网络异常、鉴权失败、showapi_res_code 非0 | 查看脚本抛出的具体错误信息，检查网络与凭证后重试 |

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "resource_package": {
      "package_id": "资源包ID",
      "package_version": "版本号",
      "course_info": {},
      "resources": [
        {
          "step_id": 1,
          "title": "步骤标题",
          "display_text": "显示文本",
          "script_text": "讲解脚本",
          "image_url": "配图URL",
          "audio_url": "音频URL"
        }
      ],
      "teaching_guide": {},
      "quality_report": {},
      "delivery_formats": ["交付格式选项"]
    },
    "quality_report": {
      "overall_score": 0.94,
      "image_quality": 0.95,
      "audio_quality": 0.95,
      "text_quality": 0.94,
      "alignment_quality": 0.93,
      "issues": ["发现问题列表"],
      "improvements": ["改进建议列表"]
    },
    "teaching_guide": {},
    "alignment_results": {},
    "total_steps": 3
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. course 为必填项，且必须是12门可选课程之一，否则任务提交失败。
2. 所有任务**强制异步执行**：先提交获取 task_id，再通过 query_task.py 轮询获取结果。
3. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
4. 教学步骤数最多3步（total_steps 取值1-3），为空时由系统根据知识点复杂度自动推断。
5. 图片与音频生成环节内置轮询等待（超时600秒、间隔5秒），整体任务耗时较长，请耐心轮询直至完成。
6. 质量评分、图文一致性校验与改进建议仅作参考，实际教学效果请结合学员反馈调整。
7. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。