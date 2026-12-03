// 扩充题库：扩充_D_大乘渡劫.js
// 正确答案位置已与总题库统一打乱，避免玩家猜答案
const EXPAND_D = [
  {
    id: "DC-N01", realm: 7, topic: "微分方程",
    q: "微分方程 y″ + y′ + y = 0 的阶是：",
    o: ["1阶", "0阶", "3阶", "2阶"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N02", realm: 7, topic: "微分方程",
    q: "下列函数中是微分方程 y′ = y 的解的是：",
    o: ["y=Ce^x", "y=C sin x", "y=Cx", "y=C/x"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N03", realm: 7, topic: "微分方程",
    q: "微分方程 y′=3x² 满足 y(0)=1 的特解是：",
    o: ["y=3x²+1", "y=x³", "y=x³+1", "y=x³+C"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N04", realm: 7, topic: "微分方程",
    q: "可分离变量方程 dy/dx = x/y 的通解是：",
    o: ["y²+x²=C", "y²-x²=C", "y=Cx", "y=x+C"],
    a: 1, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N05", realm: 7, topic: "微分方程",
    q: "可分离变量方程 dy/dx = e^x/y 的通解是：",
    o: ["y²=2e^x+C", "y²=e^x+C", "y=2e^x+C", "y²=2e^(2x)+C"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N06", realm: 7, topic: "微分方程",
    q: "齐次方程 y′ = (x+y)/x 的通解是：",
    o: ["y=x ln|x|+C", "y=ln|x|+Cx", "y=x ln|x|+Cx", "y=x² ln|x|+Cx"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N07", realm: 7, topic: "微分方程",
    q: "一阶线性方程 y′ + y = x 的通解是：",
    o: ["y=x-1+Ce^x", "y=x+1+Ce^(-x)", "y=x-1+Ce^(-x)", "y=x+Ce^(-x)"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N08", realm: 7, topic: "微分方程",
    q: "一阶线性方程 xy′ + y = x² 的通解是：",
    o: ["y=x²/3+Cx", "y=x²/3+C/x", "y=x²/2+C/x", "y=x³/3+C/x"],
    a: 1, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N09", realm: 7, topic: "微分方程",
    q: "伯努利方程 y′ + y = y² (y≠0) 的通解是：",
    o: ["y=1/(1+Ce^(-x))", "y=1/(1+Ce^x)", "y=1+Ce^x", "y=Ce^x/(1+Ce^x)"],
    a: 1, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N10", realm: 7, topic: "微分方程",
    q: "伯努利方程 y′ + (2/x)y = x y² (x>0, y≠0) 的通解是：",
    o: ["y=1/[x²(C+ln x)]", "y=x²/(C-ln x)", "y=1/[x²(C-ln x)]", "y=1/[x(C-ln x)]"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N11", realm: 7, topic: "微分方程",
    q: "二阶常系数齐次方程 y″ - 5y′ + 6y = 0 的通解是：",
    o: ["y=C₁e^(2x)+C₂e^(-3x)", "y=C₁e^(-2x)+C₂e^(-3x)", "y=C₁e^(2x)+C₂e^(3x)", "y=(C₁+C₂x)e^(2x)"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N12", realm: 7, topic: "微分方程",
    q: "二阶常系数齐次方程 y″ - y′ - 2y = 0 的通解是：",
    o: ["y=C₁e^(2x)+C₂e^(-x)", "y=C₁e^(2x)+C₂e^x", "y=(C₁+C₂x)e^(2x)", "y=C₁e^(-2x)+C₂e^x"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N13", realm: 7, topic: "微分方程",
    q: "二阶常系数齐次方程 y″ + 4y = 0 的通解是：",
    o: ["y=C₁cos4x+C₂sin4x", "y=C₁cos2x+C₂sin2x", "y=C₁e^(2x)+C₂e^(-2x)", "y=(C₁+C₂x)cos2x"],
    a: 1, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N14", realm: 7, topic: "微分方程",
    q: "二阶常系数齐次方程 y″ + 2y′ + y = 0 的通解是：",
    o: ["y=C₁e^(-x)+C₂e^x", "y=(C₁+C₂x)e^x", "y=C₁cos x+C₂sin x", "y=(C₁+C₂x)e^(-x)"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N15", realm: 7, topic: "微分方程",
    q: "二阶常系数齐次方程 y″ - 2y′ + 5y = 0 的通解是：",
    o: ["y=e^x(C₁cos2x+C₂sin2x)", "y=e^(-x)(C₁cos2x+C₂sin2x)", "y=e^x(C₁cos x+C₂sin x)", "y=e^(2x)(C₁cos x+C₂sin x)"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N16", realm: 7, topic: "微分方程",
    q: "方程 y″ + y = x² 的特解应设为：",
    o: ["y*=x(ax²+bx+c)", "y*=ax²+bx+c", "y*=a sin x+b cos x", "y*=ax²"],
    a: 1, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N17", realm: 7, topic: "微分方程",
    q: "方程 y″ - 2y′ + y = e^x 的特解应设为：",
    o: ["y*=Ax²e^x", "y*=Ae^x", "y*=Axe^x", "y*=Ax²e^(-x)"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N18", realm: 7, topic: "微分方程",
    q: "方程 y″ + 4y = cos2x 的特解应设为：",
    o: ["y*=x(Acos2x+Bsin2x)", "y*=x²(Acos2x+Bsin2x)", "y*=Acos2x+Bsin2x", "y*=Acos2x"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N19", realm: 7, topic: "微分方程",
    q: "方程 y″ + y = 0 满足 y(0)=1, y′(0)=0 的特解是：",
    o: ["y=cos x+sin x", "y=sin x", "y=cos x", "y=e^x cos x"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DC-N20", realm: 7, topic: "微分方程",
    q: "方程 y″ - 3y′ + 2y = 2e^x 的通解是：",
    o: ["y=C₁e^x+C₂e^(2x)+2xe^x", "y=C₁e^x+C₂e^(2x)-2e^x", "y=C₁e^x+C₂e^(2x)-2xe^x", "y=C₁e^x+C₂e^(2x)-xe^x"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N01", realm: 8, topic: "变上限积分",
    q: "f 连续，则 d/dx ∫(0→x²) f(t) dt = ?",
    o: ["2x f(x²)", "2x f(x)", "f(x²)", "f(x²)·x²"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N02", realm: 8, topic: "变上限积分",
    q: "f 连续，则 d/dx ∫(x→x²) f(t) dt = ?",
    o: ["2x f(x)-f(x²)", "f(x²)-f(x)", "2x f(x²)+f(x)", "2x f(x²)-f(x)"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N03", realm: 8, topic: "微积分基本定理",
    q: "f 连续，F(x)=∫₀ˣ t·f(t) dt，则 F′(x) = ?",
    o: ["f(x)", "x f′(x)", "x f(x)", "∫₀ˣ f(t) dt + x f(x)"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N04", realm: 8, topic: "变上限积分",
    q: "lim(x→0) ∫₀ˣ sin(t²) dt / x³ = ?",
    o: ["1/3", "0", "1", "1/2"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N05", realm: 8, topic: "无穷小",
    q: "x→0 时，∫₀ˣ (e^(t²)-1) dt 是 x 的几阶无穷小？",
    o: ["1阶", "3阶", "2阶", "4阶"],
    a: 1, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N06", realm: 8, topic: "积分中值定理",
    q: "f 在 [a,b] 连续，则存在 c 满足 a<c<b，使 ∫(a→b) f(x) dx = ?",
    o: ["(b-a)f′(c)", "f(c)", "(b-a)f(c)", "f(b)-f(a)"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N07", realm: 8, topic: "积分中值定理",
    q: "f 在 [0,1] 连续，则 lim(n→∞) n∫₀¹ xⁿ f(x) dx = ?",
    o: ["f(0)", "f(1)", "0", "∫₀¹ f(x) dx"],
    a: 1, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N08", realm: 8, topic: "含参变量积分",
    q: "设 I(a)=∫₀¹ x^a dx (a>-1)，则 I′(a) = ?",
    o: ["1/(a+1)²", "ln(a+1)", "1/(a+1)", "-1/(a+1)²"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N09", realm: 8, topic: "含参变量积分",
    q: "∫₀¹ x·a^x dx (a>0, a≠1) = ?",
    o: ["a/ln a + (1-a)/(ln a)²", "a/ln a", "a/ln a - (1-a)/(ln a)²", "(1-a)/(ln a)²"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N10", realm: 8, topic: "级数与积分",
    q: "∫₀¹ ∑(n=0→∞) xⁿ dx 的敛散情况是：",
    o: ["2", "1", "π²/6", "发散"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N11", realm: 8, topic: "级数",
    q: "∑(n=1→∞) 1/[n(n+1)] = ?",
    o: ["1/2", "2", "发散", "1"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N12", realm: 8, topic: "级数",
    q: "∑(n=1→∞) (-1)^(n-1)/n = ?",
    o: ["1", "发散", "π²/6", "ln 2"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N13", realm: 8, topic: "反常积分",
    q: "反常积分 ∫(1→∞) 1/x^p dx 收敛的充要条件是：",
    o: ["p ≥ 1", "p < 1", "p > 0", "p > 1"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N14", realm: 8, topic: "反常积分",
    q: "∫(0→∞) e^(-x²) dx = ?",
    o: ["π/2", "√π", "√π/2", "发散"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N15", realm: 8, topic: "反常积分",
    q: "∫(1→∞) (ln x)/x² dx = ?",
    o: ["1/2", "2", "1", "发散"],
    a: 2, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N16", realm: 8, topic: "反常积分",
    q: "∫₀¹ 1/√x dx = ?",
    o: ["1", "发散", "1/2", "2"],
    a: 3, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N17", realm: 8, topic: "多元微积分",
    q: "设 z=f(xy)，f 可导，则 z 对 x 的偏导数是：",
    o: ["y f′(xy)", "x f′(xy)", "f′(xy)", "xy f′(xy)"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N18", realm: 8, topic: "多元微积分",
    q: "设 x²+y²+z²=2z，则 z 对 x 的偏导数是：",
    o: ["x/(1-z)", "x/(z-1)", "-x/(1-z)", "x/z"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N19", realm: 8, topic: "概念辨析",
    q: "f 在 [0,1] 连续且 ∫₀¹ f(x) dx = 0，则：",
    o: ["存在 c 满足 0<c<1 且 f(c)=0", "f(x) 在 [0,1] 单调", "f(x) 恒为正", "f(x) 恒等于 0"],
    a: 0, src: "仿编（答案已验算）"
  },
  {
    id: "DJ-N20", realm: 8, topic: "概念辨析",
    q: "关于可积性，下列命题正确的是：",
    o: ["|f| 在 [a,b] 可积则 f 在 [a,b] 可积", "f 在 [a,b] 可积则 |f| 在 [a,b] 可积", "f 在 [a,b] 有界则 f 在 [a,b] 可积", "f 在 [a,b] 连续则 |f| 在 [a,b] 不可积"],
    a: 1, src: "仿编（答案已验算）"
  }
];
