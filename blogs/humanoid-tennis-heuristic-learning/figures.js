/* Native interactive bilingual (EN / 中文) SVG figures for
   /blogs/humanoid-tennis-heuristic-learning/ — zero external dependencies,
   true vector arrows & flow, full light/dark adaptation, 3-second scannability.
   All numbers verified apples-to-apples on Round-4 zero-shortcut gold benchmark. */
(function () {
    "use strict";

    var lang = document.documentElement.getAttribute("data-lang") === "zh" ? "zh" : "en";
    function t(obj) { return obj[lang] || obj.en; }

    /* =========================================================================
       DATA (100% verified Round-4 zero-shortcut gold benchmark numbers)
       ========================================================================= */
    var HL_STEPS = [
        {
            idx: "01",
            title: { en: "Read Failures", zh: "看怎么丢的分" },
            sub: { en: "misses · falls · targets", zh: "漏球 · 摔倒 · 偏靶" },
            chip: { en: "Diagnostics", zh: "定位短板" },
            detail: {
                en: "Astra inspects exact per-ball stats across blind i.i.d. matches, All-Backhand stress, and Full-DR self-play — spotting ankle-stop falls, net clips, or wide target errors immediately.",
                zh: "Astra 会先看纯随机盲测、全反手压力测试和全随机化双机对打的逐球账单——一眼定位急停撞限位、擦网或宽靶落点偏差。"
            }
        },
        {
            idx: "02",
            title: { en: "Fix the Physics", zh: "想物理对策" },
            sub: { en: "gait · ID · balance", zh: "步态 · 辨识 · 平衡" },
            chip: { en: "First Principles", zh: "物理推导" },
            detail: {
                en: "Instead of blind parameter tweaks, it invents real control fixes: off-the-ground sprinting, 2-second online weight estimation, left-arm counter-swing, and last-50 ms wrist nudging.",
                zh: "不是盲改超参，而是直接上物理方案：双脚离地小跑、开机两秒在线掂量体重、左手反摆稳重心、触球前 50 ms 修拍面。"
            }
        },
        {
            idx: "03",
            title: { en: "Edit Python", zh: "改写纯代码" },
            sub: { en: "stdlib + NumPy ≥1.24", zh: "仅用标准 NumPy" },
            chip: { en: "Zero Neural Nets", zh: "零神经网络" },
            detail: {
                en: "Edits policy.py using only Python stdlib and standard public NumPy (>=1.24) — transparent analytical math with zero neural networks, zero weights, and zero gradient descent.",
                zh: "直接修改 policy.py，只用 Python 标准库和标准公开 NumPy（>=1.24）——全程零神经网络、零隐式权重、零反向传播。"
            }
        },
        {
            idx: "04",
            title: { en: "Stress-Test", zh: "多维盲测压测" },
            sub: { en: "i.i.d. · DR · R=1.5m 1v1", zh: "纯随机 · 全DR · 宽靶对打" },
            chip: { en: "Strict Evaluation", zh: "严格评测" },
            detail: {
                en: "Tests on pure i.i.d. serves, random serve intervals, All-Backhand & Fast-Interval stress, plus Full-DR 1v1 self-play with enforced R=1.5 m wide cross-court targets.",
                zh: "同步跑纯随机发球、随机发球间隔、全反手/快节奏压测，以及双机全随机化 + R=1.5 m 宽靶强制对打，检验真实泛化能力。"
            }
        },
        {
            idx: "05",
            title: { en: "Audit & Keep", zh: "过门禁留优" },
            sub: { en: "AST + NumPy 1.26 gate", zh: "合规与兼容性验签" },
            chip: { en: "Verified Gain", zh: "实涨才留" },
            detail: {
                en: "An automated firewall blocks ML imports, hidden blobs, and non-portable NumPy APIs, then runtime-tests under NumPy 1.26.4 and checks physics integrity. Only genuine wins survive.",
                zh: "自动防火墙拦截一切 ML 库、隐藏载荷和非公开 NumPy 接口，再在 NumPy 1.26.4 下实跑并校验物理合规——只有真涨分的版本才会晋级。"
            }
        }
    ];

    var HL_STAGES = [
        {
            id: "s1",
            tag: { en: "STAGE 1 · GO BIG FIRST", zh: "阶段一 · 先放开写冲极限" },
            title: { en: "No length cap — solve all the physics", zh: "不限字数，先把物理全做透" },
            stat: { en: "21.8% → 63.7% i.i.d. SR  ·  125.3 KB  ·  59 Full-DR rallies", zh: "21.8% → 63.7% 纯随机回球率  ·  125.3 KB  ·  双机 59 拍" },
            chip: { en: "2,112-line readable master", zh: "2,112 行可读母版" },
            detail: {
                en: "With zero size limit, parallel branches focus purely on full-court physics — unlocking flight sprinting, online weight/motor ID, left-arm balance, and 50 ms contact servoing.",
                zh: "完全不卡行数，多路分支专攻满场物理控制——拿下腾空疾跑、在线辨识、左手反摆和临门 50 ms 微修拍面。"
            }
        },
        {
            id: "s2",
            tag: { en: "STAGE 2 · FUSE & SLIM DOWN", zh: "阶段二 · 代数融合无损瘦身" },
            title: { en: "3.6× smaller code, 3.1× faster CPU", zh: "体积缩 3.6 倍，跑起来反快 3.1 倍" },
            stat: { en: "125.3 → 34.9 KB  ·  1.54 ms/step  ·  62.5% SR · 59 rallies", zh: "125.3 → 34.9 KB  ·  1.54 ms/步  ·  62.5% 回球 · 59 拍" },
            chip: { en: "34,928 B champion", zh: "34,928 B 总冠" },
            detail: {
                en: "Starting from the finished master, Astra fuses joint loops into compact batch matrix products (100% standard NumPy >=1.24) — shrinking bytes 3.6×, tripling speed, and beating its parent in Full-DR self-play mean rallies.",
                zh: "基于成熟母版把逐关节循环融合成紧凑批量矩阵乘（100% 标准公开 NumPy >=1.24）——字节缩 3.6 倍、速度提 3.1 倍，且全 DR 自博弈均拍反超母版。"
            }
        }
    ];

    var ITERATIONS = [
        {
            id: 1,
            name: { en: "Base Loop", zh: "基础闭环" },
            sr: 21.8, de: 1.54, bytes: 47827, ms: 2.83, spMax: 3, spMean: 0.8,
            note: {
                en: "Learned to stand, filter noisy balls, and hit nearby shots cleanly — but walking was too slow for wide corners (All-Backhand 3.1%).",
                zh: "先学会站稳、看球、挥拍；落在身边的球能打回去，但迈步太慢追不上边角球（全反手仅 3.1%）。"
            }
        },
        {
            id: 2,
            name: { en: "Sprint & Whip", zh: "离地疾跑" },
            sr: 37.8, de: 1.27, bytes: 76292, ms: 3.67, spMax: 2, spMean: 0.8,
            note: {
                en: "Switched from walking to off-the-ground running + 10-DoF waist-arm whip. Nearly doubled i.i.d. returns, though hard stops still tipped under random weights.",
                zh: "改用离地小跑 + 10 轴扭腰甩臂，纯随机回球率近乎翻倍，但在随机体重下急停仍易摔倒。"
            }
        },
        {
            id: 3,
            name: { en: "Online Weight ID", zh: "在线掂量体重" },
            sr: 49.8, de: 1.00, bytes: 109663, ms: 3.87, spMax: 4, spMean: 1.3,
            note: {
                en: "Estimates hidden weight, racket balance & motor stiffness in 2 seconds → 94% physics survival and ~50% i.i.d. SR, though Full-DR wide-target self-play stayed at 4 rallies.",
                zh: "开机两秒在线摸清陌生体重与电机软硬，物理完好率跃至 94%、纯随机回球率逼近 50%，但双机全 DR 宽靶对打还卡在 4 拍。"
            }
        },
        {
            id: 4,
            name: { en: "Full-Court Master", zh: "放开写满场母版" },
            sr: 63.7, de: 0.58, bytes: 125309, ms: 4.84, spMax: 59, spMean: 16.0,
            note: {
                en: "2,112-line readable master with natural left-arm counterbalance, 50 ms contact servoing, and wide-target aiming → 63.7% i.i.d. SR & 59 Full-DR rallies.",
                zh: "2,112 行可读母版，融合左手自然反摆、50 ms 微修拍面与满场宽靶瞄准，纯随机回球 63.7%，全随机化双机打满 59 拍。"
            }
        },
        {
            id: 5,
            name: { en: "34.9 KB Champion", zh: "34.9 KB 总冠" },
            sr: 62.5, de: 0.61, bytes: 34928, ms: 1.54, spMax: 59, spMean: 17.5,
            note: {
                en: "Standard-NumPy algebraic fusion: 3.6× smaller (34,928 B), 3.1× faster (1.54 ms/step), 98% physics OK, 70.8% All-Backhand, and 59 max / 17.5 mean Full-DR rallies.",
                zh: "标准 NumPy 代数融合无损瘦身：代码缩 3.6 倍（34,928 B），速度快 3.1 倍（1.54 ms/步），物理完好 98%，全反手 70.8%，全 DR 宽靶自博弈最高 59 拍（均值 17.5 拍反超母版）。"
            }
        }
    ];

    var ARCH_NODES = {
        sense: {
            step: "01",
            title: { en: "Read Ball & Body", zh: "看清球与自己" },
            sub: { en: "Fit air drag & bounce", zh: "滤噪声 · 估风阻弹地" },
            codeRef: "Ball.fit / aim (both 125 KB & 35 KB)",
            detail: {
                en: "Takes noisy 20 ms-delayed ball coordinates + onboard IMU/joints, estimates air drag and floor bounce online, then computes the exact racket angle and swing speed needed to hit the randomized target.",
                zh: "吃进带噪声和 20 ms 延迟的球位与本体 IMU/关节角，顺手算出空气阻力和地面弹性，再反推出「要想把球打过网并落进随机靶点，拍面该朝哪、甩多快」。"
            }
        },
        arm: {
            step: "02a",
            title: { en: "Waist + Arm Whip", zh: "腰臂 10 轴甩鞭" },
            sub: { en: "Pick hit time & coil", zh: "挑击球点 · 转腰带手" },
            codeRef: "Arm.reference → Arm.ref",
            detail: {
                en: "Picks the cleanest moment after bounce to strike, decides forehand vs. backhand, and plans the 3 waist joints + 7 right-arm joints as one smooth whip chain with follow-through.",
                zh: "挑出最顺手的弹地后击球瞬间并选正/反手，把 3 个腰关节和 7 个右臂关节当成一条发力链联合求解，打出自然随挥。"
            }
        },
        legs: {
            step: "02b",
            title: { en: "Sprint & Footwork", zh: "离地小跑与急停" },
            sub: { en: "~2 m/s · Capture Point", zh: "腾空冲刺 · 找落脚点" },
            codeRef: "Walker.foot_plan → plan / Walk.step",
            detail: {
                en: "Uses short off-the-ground running steps to chase wide cross-court shots, looking several steps ahead so the robot arrives on time and brakes cleanly back to neutral ready stance.",
                zh: "加入短暂双脚离地腾空相去追宽幅大角来球，多步前瞻规划下一步落脚点，保证追得上球又刹得住车。"
            }
        },
        wbc: {
            step: "03",
            title: { en: "Whole-Body Balance", zh: "全身 29 轴协同平衡" },
            sub: { en: "Foot grip + left-arm swing", zh: "防打滑 · 左手自然反摆" },
            codeRef: "dynamic + Walker.step → dyn + Walk.step",
            detail: {
                en: "Solves all 29 joints together every 20 ms — keeping feet from slipping, motors within torque limits, and automatically swinging the free left arm backward to cancel the right arm’s kickback.",
                zh: "每 20 ms 统筹解算全身 29 个关节：确保脚底不滑、电机不超载，并自动把空闲左手往后甩，像真人一样抵消右手挥拍的旋转反作用力。"
            }
        },
        servo: {
            step: "04",
            title: { en: "Last-50 ms Fine-Tune", zh: "临门 50 ms 修拍执行" },
            sub: { en: "Cancel recoil → 29 motors", zh: "抵消后坐 → 输出 29 电机" },
            codeRef: "Policy.act · 1.54 ms/step",
            detail: {
                en: "In the final 50 ms before contact, predicts exact impact recoil and gently nudges the 7 right-arm motors, then converts torques into 29 target positions for the 2000 Hz PD actuators.",
                zh: "撞球前最后 50 毫秒精确预测击球后坐偏差并微调右臂 7 轴，最后转换为 29 维目标角度送给底层 2000 Hz 电机执行。"
            }
        },
        id: {
            step: "LOOP",
            title: { en: "2-Second Online Weight & Motor Adaptation", zh: "开机 2 秒在线适应体重与电机软硬" },
            sub: { en: "Identifies hidden ±25% mass, ±10 cm racket CoM & ±15% motor gains online", zh: "边走边对比预期与实测运动，在线摸清随机化的 94 维物理参数并喂回全身平衡" },
            codeRef: "InertialObserver → Fit.update (94 params)",
            detail: {
                en: "During the first ~2 seconds of every episode, compares predicted dynamics against actual motor effort to identify unknown body weight, racket balance shift, and all 58 motor Kp/Kd gains online — feeding them straight back into Whole-Body Balance.",
                zh: "每局开机前两秒，策略一边跑一边对比「模型算出的力矩」和「电机实际发的力」，在线反推出这局隐藏的机身质量、球拍重心和 58 个电机刚度阻尼，实时喂回全身平衡模块。"
            }
        }
    };

    var BENCH_DATA = {
        compact: {
            label: { en: "34.9 KB Champion", zh: "34.9 KB 紧凑总冠" },
            bytes: 34928, ms: 1.54, physOk: 98, allBH: 70.8, fastInt: 53.1,
            zones: [
                ["overall", 62.5, 0.61],
                ["forehand", 66.6, 0.56],
                ["backhand", 59.8, 0.67],
                ["forecourt", 70.7, 0.58],
                ["backcourt", 55.2, 0.66]
            ],
            spMax: 59, spMed: 5.5, spMean: 17.5, spErr: 0.59, spYstd: 0.38, spGe20: 36,
            spGames: [[5009,59,1,0.59,0.53],[5027,58,1,0.65,0.53],[5033,58,1,0.60,0.50],[5046,58,1,0.66,0.54],[5028,57,1,0.64,0.53],[5042,57,1,0.66,0.53],[5044,54,1,0.61,0.51],[5022,49,1,0.67,0.53],[5039,41,1,0.58,0.58],[5025,38,1,0.60,0.52],[5021,35,1,0.60,0.46],[5000,32,1,0.68,0.56],[5014,32,1,0.63,0.50],[5026,31,1,0.66,0.56],[5003,26,1,0.70,0.58],[5036,26,1,0.67,0.54],[5002,23,1,0.74,0.56],[5049,22,1,0.47,0.49],[5004,17,1,0.67,0.49],[5008,17,1,0.51,0.47],[5024,17,1,0.54,0.49],[5029,15,1,0.53,0.60],[5031,9,1,0.47,0.47],[5023,6,1,0.70,0.46],[5040,6,1,0.57,0.48],[5011,5,1,0.70,0.50],[5019,5,1,0.69,0.56],[5001,4,1,0.65,0.36],[5007,3,1,0.47,0.35],[5010,3,1,0.49,0.44],[5016,2,1,0.61,0.33],[5043,2,1,0.31,0.22],[5005,1,1,0.04,0.34],[5013,1,0,0.90,0.33],[5018,1,1,0.59,0.25],[5030,1,1,0.93,0.22],[5032,1,1,0.62,0.22],[5047,1,1,0.12,0.47],[5006,0,1,0,0.16],[5012,0,1,0,0.13],[5015,0,1,0,0.13],[5017,0,1,0,0.14],[5020,0,1,0,0.14],[5034,0,1,0,0.25],[5035,0,1,0,0.16],[5037,0,1,0,0.17],[5038,0,1,0,0.07],[5041,0,1,0,0.08],[5045,0,1,0,0.05],[5048,0,1,0,0.14]]
        },
        precision: {
            label: { en: "34.9 KB Precision", zh: "34.9 KB 极致精度版" },
            bytes: 34882, ms: 2.11, physOk: 97, allBH: 65.6, fastInt: 54.7,
            zones: [
                ["overall", 63.5, 0.56],
                ["forehand", 65.3, 0.55],
                ["backhand", 63.8, 0.58],
                ["forecourt", 72.1, 0.56],
                ["backcourt", 56.6, 0.56]
            ],
            spMax: 59, spMed: 5.5, spMean: 13.3, spErr: 0.58, spYstd: 0.42, spGe20: 24,
            spGames: [[5008,59,1,0.56,0.50],[5003,58,1,0.58,0.57],[5010,58,1,0.71,0.60],[5015,58,1,0.57,0.53],[5022,47,1,0.57,0.53],[5042,37,1,0.59,0.59],[5026,32,1,0.63,0.47],[5046,28,1,0.66,0.56],[5002,26,1,0.59,0.55],[5049,23,1,0.51,0.54],[5029,22,1,0.57,0.57],[5007,20,1,0.61,0.50],[5000,18,1,0.73,0.57],[5018,17,1,0.60,0.57],[5031,17,1,0.53,0.60],[5033,16,1,0.81,0.51],[5024,15,1,0.55,0.59],[5032,15,1,0.71,0.57],[5006,13,1,0.57,0.91],[5028,12,1,0.47,0.58],[5004,10,1,0.51,0.47],[5025,10,1,0.60,0.49],[5040,8,1,0.66,0.48],[5021,6,1,0.58,0.40],[5023,6,1,0.72,0.42],[5014,5,1,0.76,0.46],[5005,4,1,0.72,0.68],[5009,4,1,0.46,0.61],[5011,4,1,0.65,0.58],[5027,4,1,0.72,0.35],[5001,2,1,0.49,0.33],[5013,2,1,0.73,0.44],[5039,2,1,0.81,0.43],[5043,2,1,0.34,0.18],[5044,2,0,0.66,0.41],[5012,1,1,0.22,0.41],[5019,1,1,0.14,0.44],[5036,1,1,0.57,0.41],[5047,1,1,0.24,0.20],[5016,0,0,0,0.10],[5017,0,1,0,0.16],[5020,0,1,0,0.16],[5030,0,1,0,0.04],[5034,0,1,0,0.31],[5035,0,1,0,0.17],[5037,0,1,0,0.21],[5038,0,1,0,0.07],[5041,0,1,0,0.07],[5045,0,1,0,0.06],[5048,0,1,0,0.18]]
        },
        readable: {
            label: { en: "125.3 KB Readable", zh: "125.3 KB 可读母版" },
            bytes: 125309, ms: 4.84, physOk: 97, allBH: 67.2, fastInt: 52.1,
            zones: [
                ["overall", 63.7, 0.58],
                ["forehand", 65.5, 0.55],
                ["backhand", 63.2, 0.61],
                ["forecourt", 71.7, 0.60],
                ["backcourt", 56.5, 0.56]
            ],
            spMax: 59, spMed: 4.5, spMean: 16.0, spErr: 0.57, spYstd: 0.41, spGe20: 30,
            spGames: [[5006,59,1,0.61,0.57],[5008,59,1,0.63,0.50],[5024,59,1,0.57,0.55],[5031,59,1,0.57,0.58],[5003,58,1,0.50,0.56],[5004,58,1,0.63,0.52],[5028,58,1,0.59,0.52],[5044,58,1,0.60,0.54],[5021,56,1,0.58,0.53],[5046,30,1,0.58,0.57],[5025,27,1,0.60,0.52],[5022,25,1,0.65,0.52],[5026,25,1,0.57,0.51],[5005,24,1,0.65,0.59],[5014,21,1,0.57,0.53],[5018,13,1,0.60,0.54],[5049,13,1,0.51,0.53],[5015,12,1,0.53,0.58],[5007,10,1,0.75,0.48],[5002,9,1,0.57,0.43],[5032,9,1,0.49,0.49],[5029,8,1,0.69,0.61],[5043,7,1,0.48,0.49],[5040,5,1,0.41,0.48],[5042,5,1,0.57,0.46],[5009,4,1,0.69,0.54],[5000,3,1,0.74,0.40],[5010,3,1,0.68,0.68],[5011,3,1,0.56,0.41],[5023,3,1,0.73,0.42],[5027,3,1,0.60,0.31],[5001,2,1,0.51,0.32],[5013,2,1,0.79,0.31],[5033,2,1,0.70,0.52],[5039,2,1,0.45,0.43],[5012,1,1,0.22,0.41],[5019,1,1,0.19,0.33],[5036,1,1,0.57,0.38],[5047,1,1,0.20,0.21],[5016,0,0,0,0.10],[5017,0,1,0,0.16],[5020,0,1,0,0.16],[5030,0,1,0,0.18],[5034,0,1,0,0.31],[5035,0,1,0,0.17],[5037,0,1,0,0.21],[5038,0,1,0,0.07],[5041,0,1,0,0.07],[5045,0,1,0,0.06],[5048,0,1,0,0.18]]
        }
    };

    var ZONE_LABELS = {
        overall: { en: "Overall (800)", zh: "全 800 球总计" },
        forehand: { en: "Forehand", zh: "正手区" },
        backhand: { en: "Backhand", zh: "反手区" },
        forecourt: { en: "Forecourt", zh: "前场区" },
        backcourt: { en: "Backcourt", zh: "后场区" }
    };

    var state = {
        hlSel: "0",
        evoIdx: 4,
        evoMode: "bytes",
        archSel: "wbc",
        benchPol: "compact",
        benchBar: 0
    };

    /* =========================================================================
       FIGURE 1: TRUE SVG CLOSED-LOOP FLOW + TWO-STAGE COMPARISON
       ========================================================================= */
    function renderFig1() {
        var el = document.getElementById("fig-hl-loop");
        if (!el) return;

        var activeObj = state.hlSel === "s1" ? HL_STAGES[0] : (state.hlSel === "s2" ? HL_STAGES[1] : HL_STEPS[Number(state.hlSel)]);
        var activeTitle = state.hlSel.charAt(0) === "s" ? t(activeObj.tag) : (activeObj.idx + " · " + t(activeObj.title));

        var W = 880, H = 290;
        var bw = 148, bh = 86, gap = 24, x0 = 22, y0 = 26;

        var nodesSvg = HL_STEPS.map(function (st, i) {
            var x = x0 + i * (bw + gap);
            var active = state.hlSel === String(i);
            var cx = x + bw / 2;
            var arrowHtml = i < 4
                ? '<line x1="' + (x + bw + 3) + '" y1="' + (y0 + bh / 2) + '" x2="' + (x + bw + gap - 5) + '" y2="' + (y0 + bh / 2) + '" stroke="#94a3b8" stroke-width="1.6" marker-end="url(#arrSoft)"/>'
                : "";
            return (
                '<g class="svg-hit" data-hl="' + i + '" filter="url(#softCard)">' +
                    '<rect x="' + x + '" y="' + y0 + '" width="' + bw + '" height="' + bh + '" rx="14" fill="' + (active ? 'color-mix(in srgb, var(--tint) 60%, var(--paper))' : 'var(--paper)') + '" stroke="' + (active ? 'var(--mark)' : 'var(--rule)') + '" stroke-width="' + (active ? 1.8 : 1.1) + '"/>' +
                    '<rect x="' + (x + 12) + '" y="' + (y0 + 11) + '" width="28" height="19" rx="6" fill="' + (active ? 'var(--accent)' : 'color-mix(in srgb, var(--academic) 11%, var(--paper))') + '"/>' +
                    '<text x="' + (x + 26) + '" y="' + (y0 + 24) + '" text-anchor="middle" font-family="ui-monospace, monospace" font-size="10.2" font-weight="600" fill="' + (active ? 'var(--paper)' : 'var(--academic)') + '">' + st.idx + '</text>' +
                    '<text x="' + cx + '" y="' + (y0 + 50) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="13.2" font-weight="600" fill="var(--ink)">' + t(st.title) + '</text>' +
                    '<text x="' + cx + '" y="' + (y0 + 70) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="11" fill="var(--muted)">' + t(st.sub) + '</text>' +
                '</g>' + arrowHtml
            );
        }).join("");

        var rxEnd = x0 + bw / 2;
        var rxStart = x0 + 4 * (bw + gap) + bw / 2;
        var loopY = y0 + bh + 32;
        var loopLbl = t({ en: "repeat automatically (no gradients)", zh: "自主循环迭代（零反向传播）" });
        var lw = loopLbl.length * (lang === "zh" ? 11.5 : 6.4) + 28;

        var sy = 178, sh = 94, sw = 392;
        var s1Active = state.hlSel === "s1";
        var s2Active = state.hlSel === "s2";

        var stagesSvg =
            '<g class="svg-hit" data-hl="s1" filter="url(#softCard)">' +
                '<rect x="22" y="' + sy + '" width="' + sw + '" height="' + sh + '" rx="15" fill="' + (s1Active ? 'color-mix(in srgb, var(--academic) 12%, var(--paper))' : 'color-mix(in srgb, var(--academic) 5%, var(--paper))') + '" stroke="' + (s1Active ? 'var(--academic)' : 'color-mix(in srgb, var(--academic) 32%, var(--rule))') + '" stroke-width="' + (s1Active ? 1.8 : 1.1) + '"/>' +
                '<text x="40" y="' + (sy + 24) + '" font-family="ui-monospace, monospace" font-size="10.2" font-weight="600" fill="var(--academic)">' + t(HL_STAGES[0].tag) + '</text>' +
                '<text x="40" y="' + (sy + 50) + '" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="15" font-weight="600" fill="var(--ink)">' + t(HL_STAGES[0].title) + '</text>' +
                '<text x="40" y="' + (sy + 74) + '" font-family="ui-monospace, monospace" font-size="10.8" fill="var(--muted)">' + t(HL_STAGES[0].stat) + '</text>' +
            '</g>' +
            '<line x1="422" y1="' + (sy + sh / 2) + '" x2="456" y2="' + (sy + sh / 2) + '" stroke="var(--mark)" stroke-width="2" marker-end="url(#arrTeal)"/>' +
            '<g class="svg-hit" data-hl="s2" filter="url(#softCard)">' +
                '<rect x="466" y="' + sy + '" width="' + sw + '" height="' + sh + '" rx="15" fill="' + (s2Active ? 'color-mix(in srgb, var(--tint) 75%, var(--paper))' : 'color-mix(in srgb, var(--tint) 38%, var(--paper))') + '" stroke="' + (s2Active ? 'var(--accent)' : 'color-mix(in srgb, var(--mark) 55%, var(--rule))') + '" stroke-width="' + (s2Active ? 1.8 : 1.2) + '"/>' +
                '<text x="484" y="' + (sy + 24) + '" font-family="ui-monospace, monospace" font-size="10.2" font-weight="600" fill="var(--accent)">' + t(HL_STAGES[1].tag) + '</text>' +
                '<text x="484" y="' + (sy + 50) + '" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="15" font-weight="600" fill="var(--ink)">' + t(HL_STAGES[1].title) + '</text>' +
                '<text x="484" y="' + (sy + 74) + '" font-family="ui-monospace, monospace" font-size="10.8" font-weight="500" fill="var(--accent)">' + t(HL_STAGES[1].stat) + '</text>' +
            '</g>';

        var svg =
            '<svg class="ifig-svg" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Heuristic Learning loop">' +
                '<defs>' +
                    '<filter id="softCard" x="-6%" y="-6%" width="112%" height="122%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#102b46" flood-opacity="0.05"/></filter>' +
                    '<marker id="arrTeal" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">' +
                        '<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="var(--mark)"/>' +
                    '</marker>' +
                    '<marker id="arrSoft" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">' +
                        '<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#94a3b8"/>' +
                    '</marker>' +
                    '<marker id="arrMuted" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">' +
                        '<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="var(--muted)"/>' +
                    '</marker>' +
                '</defs>' +
                nodesSvg +
                '<path d="M ' + rxStart + ' ' + (y0 + bh + 2) + ' L ' + rxStart + ' ' + (loopY - 8) + ' Q ' + rxStart + ' ' + loopY + ' ' + (rxStart - 10) + ' ' + loopY + ' L ' + (rxEnd + 10) + ' ' + loopY + ' Q ' + rxEnd + ' ' + loopY + ' ' + rxEnd + ' ' + (loopY - 8) + ' L ' + rxEnd + ' ' + (y0 + bh + 6) + '" fill="none" stroke="var(--muted)" stroke-width="1.5" stroke-dasharray="4 3" opacity="0.7" marker-end="url(#arrMuted)"/>' +
                '<rect x="' + (W / 2 - lw / 2) + '" y="' + (loopY - 12) + '" width="' + lw + '" height="24" rx="12" fill="var(--paper)" stroke="var(--rule)" stroke-width="1"/>' +
                '<text x="' + (W / 2) + '" y="' + (loopY + 4) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="11" fill="var(--muted)">' + loopLbl + '</text>' +
                stagesSvg +
            '</svg>';

        el.innerHTML =
            '<div class="ifig">' +
                '<div class="ifig-head">' +
                    '<div>' +
                        '<div class="ifig-title">' + t({ en: "How GPT 6.3 Astra Worked — 5-Step Loop & Two Stages", zh: "Astra 的工作方式：5 步自主闭环 + 两阶段策略" }) + '</div>' +
                        '<div class="ifig-sub">' + t({ en: "Click any box to see what happens at that step.", zh: "点击图中任意一步或阶段，查看真实做法。" }) + '</div>' +
                    '</div>' +
                '</div>' +
                '<div class="ifig-body">' + svg + '</div>' +
                '<div class="ifig-inspector">' +
                    '<div style="flex:1;min-width:240px"><strong>' + activeTitle + ':</strong> ' + t(activeObj.detail) + '</div>' +
                    '<span class="mono-chip">' + t(activeObj.chip) + '</span>' +
                '</div>' +
            '</div>';

        el.querySelectorAll("[data-hl]").forEach(function (g) {
            g.addEventListener("click", function () {
                state.hlSel = g.getAttribute("data-hl");
                renderFig1();
            });
        });
    }

    /* =========================================================================
       FIGURE 2: INTERACTIVE PERFORMANCE × COMPRESSION SVG CHART
       ========================================================================= */
    function renderFig2() {
        var el = document.getElementById("fig-evolution");
        if (!el) return;

        var mode = state.evoMode;
        var sel = state.evoIdx;
        var it = ITERATIONS[sel];

        var W = 880, H = 500;
        var padL = 58, padR = 32;
        var xs = [120, 288, 456, 624, 792];

        var topYMin = 50, topYMax = 196;
        function ySR(sr) { return +(topYMax - (sr / 76) * (topYMax - topYMin)).toFixed(1); }

        var botTitleY = 244, botBase = 436, barMaxH = 122;

        var pts = ITERATIONS.map(function (d, i) { return [xs[i], ySR(d.sr)]; });

        function smoothPath(points) {
            var d = "M" + points[0][0] + " " + points[0][1];
            for (var i = 0; i < points.length - 1; i++) {
                var p0 = points[Math.max(0, i - 1)];
                var p1 = points[i];
                var p2 = points[i + 1];
                var p3 = points[Math.min(points.length - 1, i + 2)];
                var cp1x = +(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1);
                var cp1y = Math.min(topYMax, Math.max(topYMin - 4, +(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)));
                var cp2x = +(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1);
                var cp2y = Math.min(topYMax, Math.max(topYMin - 4, +(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)));
                d += " C" + cp1x + " " + cp1y + "," + cp2x + " " + cp2y + "," + p2[0] + " " + p2[1];
            }
            return d;
        }
        var lineD = smoothPath(pts);
        var areaD = lineD + " L" + pts[4][0] + " " + topYMax + " L" + pts[0][0] + " " + topYMax + " Z";

        var botTitle = {
            bytes: { en: "CODE SIZE · STANDARD NUMPY >=1.24 (KB)", zh: "代码体积 · 标准 NumPy >=1.24 (KB)" },
            ms: { en: "CPU SPEED · MS PER 50 HZ STEP", zh: "纯 CPU 耗时 · 单步毫秒 (50 Hz)" },
            rallies: { en: "FULL-DR R=1.5M SELF-PLAY · MAX RALLIES", zh: "全 DR 宽靶双机自博弈 · 最高连拍" }
        }[mode];

        var champPill = {
            bytes: { en: "−72% · 3.6× smaller", zh: "−72% · 缩小 3.6×" },
            ms: { en: "−68% · 3.1× faster", zh: "−68% · 提速 3.1×" },
            rallies: { en: "Mean 17.5", zh: "均值 17.5 拍" }
        }[mode];

        var maxVal = mode === "bytes" ? 135000 : (mode === "ms" ? 5.2 : 64);

        var topGrid = [25, 50, 75].map(function (v) {
            var gy = ySR(v);
            return (
                '<line x1="' + padL + '" y1="' + gy + '" x2="' + (W - padR) + '" y2="' + gy + '" stroke="var(--rule)" stroke-dasharray="2 5" stroke-width="1" opacity="0.65"/>' +
                '<text x="' + (padL - 12) + '" y="' + (gy + 3.5) + '" text-anchor="end" class="svg-label" font-size="10.5" opacity="0.65">' + v + '%</text>'
            );
        }).join("");

        var botTicks = mode === "bytes"
            ? [[50000, "50 KB"], [100000, "100 KB"]]
            : (mode === "ms" ? [[2.0, "2.0 ms"], [4.0, "4.0 ms"]] : [[30, "30"], [60, "60"]]);
        var botGrid = botTicks.map(function (tk) {
            var gy = +(botBase - (tk[0] / maxVal) * barMaxH).toFixed(1);
            return (
                '<line x1="' + padL + '" y1="' + gy + '" x2="' + (W - padR) + '" y2="' + gy + '" stroke="var(--rule)" stroke-dasharray="2 5" stroke-width="1" opacity="0.55"/>' +
                '<text x="' + (padL - 12) + '" y="' + (gy + 3.5) + '" text-anchor="end" class="svg-label" font-size="10.2" opacity="0.65">' + tk[1] + '</text>'
            );
        }).join("");

        var barYs = ITERATIONS.map(function (d) {
            var val = mode === "bytes" ? d.bytes : (mode === "ms" ? d.ms : d.spMax);
            return botBase - Math.max(10, Math.round((val / maxVal) * barMaxH));
        });

        var calloutSvg = "";
        if (mode === "bytes" || mode === "ms") {
            var pl = t(champPill);
            var pw = pl.length * (lang === "zh" ? 8.2 : 6.7) + 22;
            var pillY = Math.min(barYs[3] + 10, barYs[4] - 62);
            pillY = Math.max(botTitleY + 26, pillY);
            var x4Right = xs[3] + 40;
            var x5Mid = xs[4];
            calloutSvg =
                '<path d="M ' + x4Right + ' ' + (barYs[3] + 14) + ' L ' + (x5Mid - pw / 2 - 8) + ' ' + (barYs[3] + 14) + '" fill="none" stroke="var(--mark)" stroke-width="1.3" stroke-dasharray="3 3" opacity="0.65"/>' +
                '<path d="M ' + x5Mid + ' ' + (pillY + 13) + ' L ' + x5Mid + ' ' + (barYs[4] - 28) + '" fill="none" stroke="var(--mark)" stroke-width="1.3" stroke-dasharray="3 3" opacity="0.65"/>' +
                '<rect x="' + (x5Mid - pw / 2) + '" y="' + (pillY - 12) + '" width="' + pw + '" height="24" rx="12" fill="var(--tint)" stroke="var(--mark)" stroke-width="1.2"/>' +
                '<text x="' + x5Mid + '" y="' + (pillY + 3.8) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="11" font-weight="700" fill="var(--accent)">' + pl + '</text>';
        } else {
            var plR = t(champPill);
            var pwR = plR.length * (lang === "zh" ? 9.5 : 7.0) + 20;
            var pillYR = Math.max(botTitleY + 20, barYs[4] - 46);
            calloutSvg =
                '<rect x="' + (xs[4] - pwR / 2) + '" y="' + (pillYR - 11) + '" width="' + pwR + '" height="22" rx="11" fill="var(--tint)" stroke="var(--mark)" stroke-width="1.2"/>' +
                '<text x="' + xs[4] + '" y="' + (pillYR + 3.5) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="10.8" font-weight="700" fill="var(--accent)">' + plR + '</text>';
        }

        var colsSvg = ITERATIONS.map(function (d, i) {
            var x = xs[i], y = pts[i][1];
            var active = i === sel;
            var isChamp = i === 4;
            var by = barYs[i];
            var bh = botBase - by;

            var mainLbl = mode === "bytes"
                ? (d.bytes / 1000).toFixed(1) + " KB"
                : (mode === "ms" ? d.ms.toFixed(2) + " ms" : d.spMax + (lang === "zh" ? " 拍" : ""));

            var growthGrads = ["url(#barSky1)", "url(#barSky2)", "url(#barSky3)", "url(#barSky4)", "url(#barTeal)"];
            var fillGrad = growthGrads[i];
            if (mode === "rallies") {
                fillGrad = d.spMax >= 40 ? (isChamp ? "url(#barTeal)" : "url(#barTealSoft)") : "url(#barSky1)";
            }

            var barOpacity = active || isChamp ? 1 : 0.88;
            var bw = isChamp ? 68 : 60;

            return (
                '<g class="svg-hit" data-evo-idx="' + i + '">' +
                    '<rect x="' + (x - 76) + '" y="24" width="152" height="464" fill="transparent"/>' +
                    (active ? '<line x1="' + x + '" y1="' + (y + 12) + '" x2="' + x + '" y2="' + (botBase + 4) + '" stroke="var(--mark)" stroke-dasharray="2 4" stroke-width="1.1" opacity="0.42"/>' : '') +
                    (active || isChamp ? '<circle cx="' + x + '" cy="' + y + '" r="' + (active ? 12 : 9.5) + '" fill="#0d9488" opacity="' + (active ? 0.13 : 0.08) + '"/>' : '') +
                    '<circle cx="' + x + '" cy="' + y + '" r="' + (active ? 5.6 : 4.5) + '" fill="' + (active || isChamp ? '#0d9488' : 'var(--paper)') + '" stroke="#0d9488" stroke-width="2.2"/>' +
                    '<text x="' + x + '" y="' + (y - 14) + '" text-anchor="middle" font-family="DM Sans, system-ui, sans-serif" font-weight="' + (isChamp || active ? 650 : 560) + '" font-size="' + (isChamp || active ? 15 : 13) + '" fill="' + (isChamp || active ? 'var(--accent)' : 'var(--ink)') + '">' + d.sr.toFixed(1) + '%</text>' +
                    '<rect x="' + (x - bw / 2) + '" y="' + by + '" width="' + bw + '" height="' + bh + '" rx="7" fill="' + fillGrad + '" opacity="' + barOpacity + '"/>' +
                    '<text x="' + x + '" y="' + (by - 10) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-weight="' + (isChamp || active ? 650 : 560) + '" font-size="' + (isChamp || active ? 13.2 : 12.2) + '" fill="' + (isChamp ? 'var(--accent)' : 'var(--ink)') + '">' + mainLbl + '</text>' +
                    '<text x="' + x + '" y="462" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="12.4" font-weight="' + (active || isChamp ? 620 : 520) + '" fill="' + (active || isChamp ? 'var(--ink)' : 'var(--copy)') + '">' + (lang === "zh" ? "第 " + d.id + " 轮" : "Iteration " + d.id) + '</text>' +
                    '<text x="' + x + '" y="481" text-anchor="middle" class="svg-label" font-size="11.2" font-weight="' + (active ? 560 : 400) + '" fill="' + (active ? 'var(--accent)' : 'var(--muted)') + '">' + t(d.name) + '</text>' +
                '</g>'
            );
        }).join("");

        var svg =
            '<svg class="ifig-svg" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Evolution curve">' +
                '<defs>' +
                    '<linearGradient id="srStroke" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#0891b2"/><stop offset="100%" stop-color="#0d9488"/></linearGradient>' +
                    '<linearGradient id="srArea" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#0ea5a4" stop-opacity="0.11"/><stop offset="100%" stop-color="#0ea5a4" stop-opacity="0.0"/></linearGradient>' +
                    '<linearGradient id="barTeal" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#2dd4bf"/><stop offset="100%" stop-color="#0d9488"/></linearGradient>' +
                    '<linearGradient id="barTealSoft" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#99f6e4"/><stop offset="100%" stop-color="#5eead4"/></linearGradient>' +
                    '<linearGradient id="barSky1" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#e0e7ff"/><stop offset="100%" stop-color="#c7d2fe"/></linearGradient>' +
                    '<linearGradient id="barSky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#c7d2fe"/><stop offset="100%" stop-color="#a5b4fc"/></linearGradient>' +
                    '<linearGradient id="barSky3" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#a5b4fc"/><stop offset="100%" stop-color="#818cf8"/></linearGradient>' +
                    '<linearGradient id="barSky4" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#818cf8"/><stop offset="100%" stop-color="#5b6ee1"/></linearGradient>' +
                '</defs>' +
                '<text x="' + padL + '" y="24" font-family="ui-monospace, monospace" font-size="10.8" font-weight="600" letter-spacing="0.07em" fill="var(--accent)">' + t({ en: "BLIND i.i.d. RETURN RATE · 100 EPISODES / 800 PLANNED BALLS", zh: "纯 i.i.d. 盲测回球率 · 100 局全 800 计划球" }) + '</text>' +
                topGrid +
                '<line x1="' + padL + '" y1="' + topYMax + '" x2="' + (W - padR) + '" y2="' + topYMax + '" stroke="var(--rule)" stroke-width="1"/>' +
                '<path d="' + areaD + '" fill="url(#srArea)"/>' +
                '<path d="' + lineD + '" fill="none" stroke="url(#srStroke)" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>' +
                '<text x="' + padL + '" y="' + botTitleY + '" font-family="ui-monospace, monospace" font-size="10.8" font-weight="600" letter-spacing="0.07em" fill="var(--academic)">' + t(botTitle) + '</text>' +
                botGrid +
                '<line x1="' + padL + '" y1="' + botBase + '" x2="' + (W - padR) + '" y2="' + botBase + '" stroke="var(--rule)" stroke-width="1.2"/>' +
                calloutSvg +
                colsSvg +
            '</svg>';

        el.innerHTML =
            '<div class="ifig">' +
                '<div class="ifig-head">' +
                    '<div>' +
                        '<div class="ifig-title">' + t({ en: "Performance Up. Code Down.", zh: "性能一路爬升，代码体量 3.6× 下探" }) + '</div>' +
                        '<div class="ifig-sub">' + t({ en: "All 5 milestones evaluated on the exact same strict benchmark; hover or switch metrics.", zh: "五轮里程碑全部在同一套严格基准上测出；悬停或右上角切换对比维度。" }) + '</div>' +
                    '</div>' +
                    '<div class="ifig-pills" role="group" aria-label="Bottom chart metric">' +
                        '<button type="button" data-evo-mode="bytes" aria-pressed="' + (mode === "bytes") + '">' + t({ en: "Bytes", zh: "字节数" }) + '</button>' +
                        '<button type="button" data-evo-mode="ms" aria-pressed="' + (mode === "ms") + '">' + t({ en: "Speed", zh: "推理耗时" }) + '</button>' +
                        '<button type="button" data-evo-mode="rallies" aria-pressed="' + (mode === "rallies") + '">' + t({ en: "Self-Play", zh: "自博弈" }) + '</button>' +
                    '</div>' +
                '</div>' +
                '<div class="ifig-body">' + svg + '</div>' +
                '<div class="ifig-inspector">' +
                    '<div style="flex:1;min-width:260px"><strong>' + (lang === "zh" ? "第 " + it.id + " 轮" : "Iteration " + it.id) + ' · ' + t(it.name) + ':</strong> ' + t(it.note) + '</div>' +
                    '<span class="mono-chip">SR ' + it.sr.toFixed(1) + '% · DE ' + it.de.toFixed(2) + 'm · ' + it.bytes.toLocaleString() + ' B · ' + it.ms.toFixed(2) + ' ms · ' + it.spMax + (lang === "zh" ? ' 拍' : ' rallies') + '</span>' +
                '</div>' +
            '</div>';

        el.querySelectorAll("[data-evo-mode]").forEach(function (b) {
            b.addEventListener("click", function () { state.evoMode = b.getAttribute("data-evo-mode"); renderFig2(); });
        });
        el.querySelectorAll("[data-evo-idx]").forEach(function (g) {
            function select() {
                var ni = Number(g.getAttribute("data-evo-idx"));
                if (ni !== state.evoIdx) { state.evoIdx = ni; renderFig2(); }
            }
            g.addEventListener("mouseenter", select);
            g.addEventListener("click", select);
        });
    }

    /* =========================================================================
       FIGURE 3: 3-SECOND SCANNABLE TRUE SVG PIPELINE (LEFT -> RIGHT + FEEDBACK)
       ========================================================================= */
    function renderFig3() {
        var el = document.getElementById("fig-architecture");
        if (!el) return;

        var sel = state.archSel;
        var active = ARCH_NODES[sel];
        var W = 880, H = 324;

        function box(key, x, y, w, h, style) {
            var n = ARCH_NODES[key];
            var on = sel === key;
            var cx = x + w / 2;
            var fill = "var(--paper)";
            var stroke = "var(--rule)";
            var badgeBg = "color-mix(in srgb, var(--academic) 11%, var(--paper))";
            var badgeFg = "var(--academic)";

            if (style === "indigo") {
                fill = "color-mix(in srgb, var(--academic) 7%, var(--paper))";
                stroke = "color-mix(in srgb, var(--academic) 34%, var(--rule))";
                badgeBg = "color-mix(in srgb, var(--academic) 14%, var(--paper))";
                badgeFg = "var(--academic)";
            } else if (style === "output") {
                fill = "color-mix(in srgb, var(--tint) 58%, var(--paper))";
                stroke = "color-mix(in srgb, var(--mark) 62%, var(--rule))";
                badgeBg = "var(--paper)";
                badgeFg = "var(--accent)";
            }
            if (on) {
                fill = style === "indigo"
                    ? "color-mix(in srgb, var(--academic) 14%, var(--paper))"
                    : "color-mix(in srgb, var(--tint) 78%, var(--paper))";
                stroke = style === "indigo" ? "var(--academic)" : "var(--accent)";
                badgeBg = style === "indigo" ? "var(--academic)" : "var(--accent)";
                badgeFg = "#ffffff";
            }

            return (
                '<g class="svg-hit" data-arch="' + key + '" filter="url(#softCard3)">' +
                    '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="15" fill="' + fill + '" stroke="' + stroke + '" stroke-width="' + (on ? 1.8 : 1.15) + '"/>' +
                    '<rect x="' + (cx - 22) + '" y="' + (y + 13) + '" width="44" height="19" rx="9.5" fill="' + badgeBg + '"/>' +
                    '<text x="' + cx + '" y="' + (y + 26) + '" text-anchor="middle" font-family="ui-monospace, monospace" font-size="10.2" font-weight="600" fill="' + badgeFg + '">' + n.step + '</text>' +
                    '<text x="' + cx + '" y="' + (y + h / 2 + 6) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="14" font-weight="600" fill="var(--ink)">' + t(n.title) + '</text>' +
                    '<text x="' + cx + '" y="' + (y + h - 18) + '" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="11.2" fill="var(--muted)">' + t(n.sub) + '</text>' +
                '</g>'
            );
        }

        var idOn = sel === "id";
        var idNode = ARCH_NODES.id;

        var svg =
            '<svg class="ifig-svg" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="50 Hz control pipeline">' +
                '<defs>' +
                    '<filter id="softCard3" x="-6%" y="-6%" width="112%" height="122%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#102b46" flood-opacity="0.05"/></filter>' +
                    '<marker id="aFlow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">' +
                        '<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#64748b"/>' +
                    '</marker>' +
                    '<marker id="aAmber" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">' +
                        '<path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#d97706"/>' +
                    '</marker>' +
                '</defs>' +
                '<path d="M 200 100 C 218 100, 218 68, 234 68" fill="none" stroke="#94a3b8" stroke-width="1.7" marker-end="url(#aFlow)"/>' +
                '<path d="M 200 136 C 218 136, 218 168, 234 168" fill="none" stroke="#94a3b8" stroke-width="1.7" marker-end="url(#aFlow)"/>' +
                '<path d="M 424 68 C 442 68, 442 100, 458 100" fill="none" stroke="#94a3b8" stroke-width="1.7" marker-end="url(#aFlow)"/>' +
                '<path d="M 424 168 C 442 168, 442 136, 458 136" fill="none" stroke="#94a3b8" stroke-width="1.7" marker-end="url(#aFlow)"/>' +
                '<line x1="650" y1="118" x2="684" y2="118" stroke="#94a3b8" stroke-width="1.8" marker-end="url(#aFlow)"/>' +
                '<path d="M 773 198 L 773 266 Q 773 276 763 276 L 656 276" fill="none" stroke="#d97706" stroke-width="1.5" stroke-dasharray="4 3" opacity="0.72" marker-end="url(#aAmber)"/>' +
                '<line x1="556" y1="242" x2="556" y2="203" stroke="#d97706" stroke-width="1.7" opacity="0.82" marker-end="url(#aAmber)"/>' +
                box("sense", 22, 38, 178, 160, "plain") +
                box("arm", 238, 22, 186, 86, "plain") +
                box("legs", 238, 124, 186, 86, "plain") +
                box("wbc", 462, 38, 188, 160, "indigo") +
                box("servo", 688, 38, 170, 160, "output") +
                '<g class="svg-hit" data-arch="id" filter="url(#softCard3)">' +
                    '<rect x="238" y="242" width="412" height="66" rx="15" fill="' + (idOn ? 'color-mix(in srgb, #f59e0b 16%, var(--paper))' : 'color-mix(in srgb, #f59e0b 6%, var(--paper))') + '" stroke="' + (idOn ? '#b45309' : 'color-mix(in srgb, #d97706 48%, var(--rule))') + '" stroke-width="' + (idOn ? 1.8 : 1.15) + '"/>' +
                    '<text x="444" y="268" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="13.2" font-weight="600" fill="var(--ink)">↻  ' + t(idNode.title) + '</text>' +
                    '<text x="444" y="291" text-anchor="middle" font-family="DM Sans, PingFang SC, system-ui, sans-serif" font-size="10.8" fill="var(--muted)">' + t(idNode.sub) + '</text>' +
                '</g>' +
            '</svg>';

        el.innerHTML =
            '<div class="ifig">' +
                '<div class="ifig-head">' +
                    '<div>' +
                        '<div class="ifig-title">' + t({ en: "One 20 ms Tick Inside the 34.9 KB Brain (Left → Right)", zh: "一帧 20 ms 里，这 34.9 KB 的大脑怎么打出一拍？（从左到右）" }) + '</div>' +
                        '<div class="ifig-sub">' + t({ en: "Click any block to see its plain-English role and exact code function.", zh: "点击任意模块，看人话解释与开源代码里的对应函数。" }) + '</div>' +
                    '</div>' +
                '</div>' +
                '<div class="ifig-body">' + svg + '</div>' +
                '<div class="ifig-inspector">' +
                    '<div style="flex:1;min-width:260px"><strong>' + t(active.title) + ':</strong> ' + t(active.detail) + '</div>' +
                    '<span class="mono-chip">' + active.codeRef + '</span>' +
                '</div>' +
            '</div>';

        el.querySelectorAll("[data-arch]").forEach(function (g) {
            g.addEventListener("click", function () {
                state.archSel = g.getAttribute("data-arch");
                renderFig3();
            });
        });
    }

    /* =========================================================================
       FIGURE 4: INTERACTIVE 4-ZONE + 50-MATCH FULL-DR SELF-PLAY EXPLORER
       ========================================================================= */
    function renderFig4() {
        var el = document.getElementById("fig-benchmark");
        if (!el) return;

        var polKey = state.benchPol;
        var d = BENCH_DATA[polKey];
        var bi = Math.min(d.spGames.length - 1, Math.max(0, state.benchBar));
        var gm = d.spGames[bi];

        var zonesHtml = d.zones.map(function (z, idx) {
            var zKey = z[0], sr = z[1], de = z[2];
            var fillCls = idx === 0 ? "primary" : (idx >= 3 ? "alt" : "");
            return (
                '<div class="zone-row">' +
                    '<span class="zone-name">' + t(ZONE_LABELS[zKey]) + '</span>' +
                    '<div class="zone-track"><div class="zone-fill ' + fillCls + '" style="width:' + sr + '%"></div></div>' +
                    '<span class="zone-metric">' + sr.toFixed(1) + '% <span>· ' + de.toFixed(2) + 'm</span></span>' +
                '</div>'
            );
        }).join("");

        var W = 430, H = 200, padL = 28, padR = 8, padT = 18, padB = 26;
        var plotW = W - padL - padR, plotH = H - padT - padB;
        var step = plotW / 50;
        var yCap = 64;

        var gridSvg = [15, 30, 45, 60].map(function (v) {
            var gy = +(padT + plotH - (v / yCap) * plotH).toFixed(1);
            return (
                '<line x1="' + padL + '" y1="' + gy + '" x2="' + (W - padR) + '" y2="' + gy + '" stroke="var(--rule)" stroke-dasharray="2 3" stroke-width="0.9"/>' +
                '<text x="' + (padL - 5) + '" y="' + (gy + 3.5) + '" text-anchor="end" class="svg-label" font-size="9.5">' + v + '</text>'
            );
        }).join("");

        var meanY = +(padT + plotH - (d.spMean / yCap) * plotH).toFixed(1);

        var barsSvg = d.spGames.map(function (g, i) {
            var hits = g[1];
            var bh = hits > 0 ? Math.max(3, Math.round((hits / yCap) * plotH)) : 2;
            var x = +(padL + i * step + 1).toFixed(1);
            var w = Math.max(2.5, +(step - 2).toFixed(1));
            var y = +(padT + plotH - bh).toFixed(1);
            var col = hits >= 40 ? "#0d9488" : (hits >= 15 ? "#818cf8" : "#cbd5e1");
            var isAct = i === bi;
            return '<rect class="sp-bar-rect' + (isAct ? ' is-active' : '') + '" data-sp-i="' + i + '" x="' + x + '" y="' + y + '" width="' + w + '" height="' + bh + '" rx="1.8" fill="' + col + '" opacity="' + (isAct ? 1 : 0.85) + '"/>';
        }).join("");

        var spSvg =
            '<svg class="ifig-svg" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="50 Full-DR self-play matches">' +
                gridSvg +
                '<line x1="' + padL + '" y1="' + (padT + plotH) + '" x2="' + (W - padR) + '" y2="' + (padT + plotH) + '" stroke="var(--rule)" stroke-width="1"/>' +
                barsSvg +
                '<line x1="' + padL + '" y1="' + meanY + '" x2="' + (W - padR) + '" y2="' + meanY + '" stroke="var(--ink)" stroke-dasharray="4 3" stroke-width="1.2"/>' +
                '<text x="' + (W - padR) + '" y="' + (meanY - 5) + '" text-anchor="end" class="svg-val" font-size="9.5" fill="var(--ink)">' + t({ en: "Mean " + d.spMean.toFixed(1) + " · Max " + d.spMax + " (80s cap)", zh: "均值 " + d.spMean.toFixed(1) + " · 最高 " + d.spMax + " 拍" }) + '</text>' +
                '<text x="' + (padL + plotW / 2) + '" y="' + (H - 4) + '" text-anchor="middle" class="svg-label" font-size="10">' + t({ en: "50 Full-DR R=1.5m matches sorted by verified rallies (hover any bar)", zh: "50 局全 DR 宽靶双机对打按有效连拍排序（悬停柱条查种子）" }) + '</text>' +
            '</svg>';

        el.innerHTML =
            '<div class="ifig">' +
                '<div class="ifig-head">' +
                    '<div>' +
                        '<div class="ifig-title">' + t({ en: "Blind i.i.d. 4-Zone Return Rate & 50-Match Full-DR Self-Play", zh: "纯随机四区回球率 & 50 局双机全随机化自博弈" }) + '</div>' +
                        '<div class="ifig-sub">' + t({ en: "Compare all three NumPy-portable policies; hover any self-play bar to inspect seed, target error & movement.", zh: "右上角切换三档开源版本；悬停右侧柱条查看该局真实种子、靶点误差与跑动幅度。" }) + '</div>' +
                    '</div>' +
                    '<div class="ifig-pills" role="group" aria-label="Select benchmark policy">' +
                        '<button type="button" data-bench-pol="compact" aria-pressed="' + (polKey === "compact") + '">34.9 KB</button>' +
                        '<button type="button" data-bench-pol="precision" aria-pressed="' + (polKey === "precision") + '">34.9 KB Prec</button>' +
                        '<button type="button" data-bench-pol="readable" aria-pressed="' + (polKey === "readable") + '">125.3 KB</button>' +
                    '</div>' +
                '</div>' +
                '<div class="ifig-body">' +
                    '<div class="bench-grid">' +
                        '<div>' +
                            '<div class="bench-panel-title">' + t({ en: "100 Unseen i.i.d. Matches · 4 Court Zones", zh: "100 局纯随机盲测 · 正/反/前/后场" }) + '</div>' +
                            '<div class="zone-rows">' + zonesHtml + '</div>' +
                        '</div>' +
                        '<div>' +
                            '<div class="bench-panel-title">' + t({ en: "50 Full-DR 1v1 Matches · R=1.5m Wide Targets", zh: "50 局全 DR 宽靶对打（R=1.5 m · 80 秒上限）" }) + '</div>' +
                            spSvg +
                        '</div>' +
                    '</div>' +
                '</div>' +
                '<div class="ifig-inspector">' +
                    '<div><strong>' + t(d.label) + ':</strong> ' +
                        t({
                            en: d.bytes.toLocaleString() + " B · " + d.ms.toFixed(2) + " ms/step · " + d.physOk + "% phys OK · All-BH " + d.allBH.toFixed(1) + "% · Fast-Int " + d.fastInt.toFixed(1) + "% · SP err " + d.spErr.toFixed(2) + " m · y_std " + d.spYstd.toFixed(2) + " m.",
                            zh: d.bytes.toLocaleString() + " B · 单步 " + d.ms.toFixed(2) + " ms · 物理完好 " + d.physOk + "% · 全反手 " + d.allBH.toFixed(1) + "% · 快节奏 " + d.fastInt.toFixed(1) + "% · 自博弈误差 " + d.spErr.toFixed(2) + " m · 横向跑动 " + d.spYstd.toFixed(2) + " m。"
                        }) +
                    '</div>' +
                    '<span class="mono-chip" id="sp-hover-chip">' + t({ en: "Seed #" + gm[0] + " · " + gm[1] + " rallies · err " + gm[3].toFixed(2) + "m · y_std " + gm[4].toFixed(2) + "m", zh: "种子 #" + gm[0] + " · " + gm[1] + " 拍 · 误差 " + gm[3].toFixed(2) + "m · 跑动 " + gm[4].toFixed(2) + "m" }) + '</span>' +
                '</div>' +
            '</div>';

        el.querySelectorAll("[data-bench-pol]").forEach(function (b) {
            b.addEventListener("click", function () {
                state.benchPol = b.getAttribute("data-bench-pol");
                state.benchBar = 0;
                renderFig4();
            });
        });

        var chip = el.querySelector("#sp-hover-chip");
        var bars = el.querySelectorAll(".sp-bar-rect");
        bars.forEach(function (rect) {
            function highlightBar() {
                var i = Number(rect.getAttribute("data-sp-i"));
                state.benchBar = i;
                var g = d.spGames[i];
                bars.forEach(function (r) {
                    var on = Number(r.getAttribute("data-sp-i")) === i;
                    r.classList.toggle("is-active", on);
                    r.setAttribute("opacity", on ? "1" : "0.85");
                });
                if (chip) {
                    chip.textContent = lang === "zh"
                        ? ("种子 #" + g[0] + " · " + g[1] + " 拍 · 误差 " + g[3].toFixed(2) + "m · 跑动 " + g[4].toFixed(2) + "m")
                        : ("Seed #" + g[0] + " · " + g[1] + " rallies · err " + g[3].toFixed(2) + "m · y_std " + g[4].toFixed(2) + "m");
                }
            }
            rect.addEventListener("mouseenter", highlightBar);
            rect.addEventListener("click", highlightBar);
        });
    }

    function renderAll() {
        renderFig1();
        renderFig2();
        renderFig3();
        renderFig4();
    }

    window.BlogFigures = {
        setLang: function (nextLang) {
            lang = nextLang === "zh" ? "zh" : "en";
            renderAll();
        }
    };

    renderAll();
})();
