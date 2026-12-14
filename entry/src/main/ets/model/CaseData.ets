/**
 * 迷雾档案 · 校园线索推理
 * 业务数据与类型定义（纯数据，不含 UI 与持久化依赖）
 */

export interface Requirement {
  flags: string[];
  clues: string[];
}

export interface Effect {
  addFlags: string[];
  addClues: string[];
  unlockScene: string;
}

export interface ActionDef {
  id: string;
  label: string;
  cost: number;
  narrative: string;
  effect: Effect;
}

export interface EventDef {
  id: string;
  sceneId: string;
  title: string;
  text: string;
  once: boolean;
  reqFlags: string[];
  reqClues: string[];
  actions: ActionDef[];
}

export interface ClueDef {
  id: string;
  title: string;
  text: string;
  reqFlags: string[];
  reqClues: string[];
  key: boolean; // 是否为推理链关键线索
}

export interface SceneDef {
  id: string;
  name: string;
  intro: string;
  reqFlags: string[];
  reqClues: string[];
}

export interface EndingDef {
  id: string;
  title: string;
  kind: string;
  text: string;
}

export interface SuspectDef {
  id: string;
  name: string;
  role: string;
}

/** 场景解锁条件：flag 与 clue 条件全部满足才能进入 */
export const SCENES: SceneDef[] = [
  {
    id: 'library',
    name: '旧图书馆 · 二层',
    intro: '凌晨一点，整栋楼只剩应急灯。借阅台后的登记册摊开着，像有人刚翻过。',
    reqFlags: [],
    reqClues: []
  },
  {
    id: 'lab',
    name: '实验楼 · 三层走廊',
    intro: '门禁指示灯还在闪红色。走廊尽头那间实验室的门虚掩着，冷气顺着门缝往外钻。',
    reqFlags: ['flag_lab_access'],
    reqClues: []
  },
  {
    id: 'tower',
    name: '钟楼 · 天台',
    intro: '风很大。天台铁门上的锁被人换过，地上有一小截断掉的挂绳。',
    reqFlags: ['flag_warned'],
    reqClues: ['cl_earphone']
  }
];

export const SUSPECTS: SuspectDef[] = [
  { id: 'su_lin', name: '林晓', role: '失踪者本人 / 大三 · 物理系' },
  { id: 'su_zhou', name: '周老师', role: '实验楼夜间值班教师' },
  { id: 'su_chen', name: '陈默', role: '同班同学 / 自习室最后离开者' }
];

export const CLUES: ClueDef[] = [
  {
    id: 'cl_roster',
    title: '借阅登记册',
    text: '23:40 有一行被涂改过的借阅记录，签名只剩一半，纸背压出的笔迹是「周」。',
    reqFlags: ['flag_roster'],
    reqClues: [],
    key: false
  },
  {
    id: 'cl_earphone',
    title: '掉落的耳机',
    text: '右耳塞外壳裂了，塞着一小片被撕下的书页，上面是钟楼的结构草图。',
    reqFlags: ['flag_earphone'],
    reqClues: [],
    key: false
  },
  {
    id: 'cl_access',
    title: '门禁刷卡记录',
    text: '23:52 有人用教师卡刷开三层实验室；同一分钟，天台门禁也被远程放行。',
    reqFlags: ['flag_accesslog', 'flag_duty'],
    reqClues: [],
    key: true
  },
  {
    id: 'cl_record',
    title: '午夜录音',
    text: '录音里有两个人的声音：一个在劝「别上去」，另一个只回了一句「来不及了」。',
    reqFlags: ['flag_cctv', 'flag_earphone'],
    reqClues: [],
    key: true
  },
  {
    id: 'cl_note',
    title: '实验室留言条',
    text: '便签上写着：「数据我带走，别找我。周五之前会回来。」落款是林晓。',
    reqFlags: ['flag_note'],
    reqClues: [],
    key: false
  },
  {
    id: 'cl_ticket',
    title: '教师卡借用登记',
    text: '宿管处的借用本显示：23:31 周老师借走了备用教师卡，归还时间是第二天早上 07:10。',
    reqFlags: ['flag_labkey', 'flag_roster'],
    reqClues: [],
    key: true
  }
];

/** 推理命题：玩家在“推理验证”页逐条验证，条件齐了才能支撑最终指认 */
export interface DeductionDef {
  id: string;
  title: string;
  detail: string;
  reqClues: string[];
}

export const DEDUCTIONS: DeductionDef[] = [
  {
    id: 'd_tower',
    title: '23:52 有人同时放行实验室与天台',
    detail: '门禁记录里实验室与天台是同一分钟被放行的，说明持卡人当时就在设备旁。',
    reqClues: ['cl_access']
  },
  {
    id: 'd_two',
    title: '天台当晚有两个人',
    detail: '录音里出现了第二个人声，与“林晓独自上天台”的说法矛盾。',
    reqClues: ['cl_record']
  },
  {
    id: 'd_locker',
    title: '锁门的人手里有教师卡',
    detail: '教师卡借用登记 + 留言条时间线，把“锁门”与持卡人绑定在一起。',
    reqClues: ['cl_ticket', 'cl_note']
  }
];

export function findDeduction(id: string): DeductionDef | undefined {
  return DEDUCTIONS.find((d: DeductionDef) => d.id === id);
}

export const EVENTS: EventDef[] = [
  {
    id: 'ev_roster',
    sceneId: 'library',
    title: '翻开的借阅登记册',
    text: '登记册停在 23:40 这一页，墨迹还没干透。',
    once: true,
    reqFlags: [],
    reqClues: [],
    actions: [
      {
        id: 'read',
        label: '仔细比对笔迹',
        cost: 1,
        narrative: '你把纸页对着应急灯看，背面的压痕显出半个「周」字。',
        effect: { addFlags: ['flag_roster'], addClues: [], unlockScene: '' }
      },
      {
        id: 'skip',
        label: '先不动它',
        cost: 0,
        narrative: '你没有碰登记册，把位置记在了心里。',
        effect: { addFlags: [], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_earphone',
    sceneId: 'library',
    title: '桌角卡着的耳机',
    text: '一只白色无线耳机卡在桌缝里，外壳已经裂了。',
    once: true,
    reqFlags: [],
    reqClues: [],
    actions: [
      {
        id: 'pick',
        label: '撬开外壳看看',
        cost: 1,
        narrative: '外壳里塞着一小片书页，画着钟楼的剖面和一条通风管道。',
        effect: { addFlags: ['flag_earphone'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_zhou',
    sceneId: 'library',
    title: '巡夜的老周',
    text: '管理员老周拎着钥匙串走过来，看见你时明显愣了一下。他还没走远，可以再问一次，但每次都要花行动点。',
    once: false,
    reqFlags: ['flag_roster'],
    reqClues: [],
    actions: [
      {
        id: 'ask',
        label: '问他实验楼的门禁卡',
        cost: 1,
        narrative: '「教师卡？我这张早丢了。」他说完就低头去开抽屉，钥匙串上少了一把。',
        effect: { addFlags: ['flag_labkey'], addClues: [], unlockScene: '' }
      },
      {
        id: 'push',
        label: '追问登记册上的签名',
        cost: 1,
        narrative: '老周沉默很久，最后只说：「你别上钟楼。」',
        effect: { addFlags: ['flag_warned'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_shelf',
    sceneId: 'library',
    title: '被抽空的书架',
    text: '整排书里空出一个缺口，灰尘轮廓显示有本书被匆忙抽走。',
    once: true,
    reqFlags: ['flag_earphone'],
    reqClues: [],
    actions: [
      {
        id: 'check',
        label: '查图书检索系统',
        cost: 1,
        narrative: '系统显示这本书最后一次借出是三天前，借阅人：林晓。借阅权限同时开通了实验楼门禁。',
        effect: { addFlags: ['flag_lab_access'], addClues: [], unlockScene: 'lab' }
      }
    ]
  },
  {
    id: 'ev_accesslog',
    sceneId: 'lab',
    title: '门禁读卡器',
    text: '读卡器的缓存里还留着昨夜最后几条记录。',
    once: true,
    reqFlags: [],
    reqClues: [],
    actions: [
      {
        id: 'dump',
        label: '导出缓存记录',
        cost: 1,
        narrative: '23:52，教师卡刷开三层；同一分钟，天台门禁被远程放行。',
        effect: { addFlags: ['flag_accesslog'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_bench',
    sceneId: 'lab',
    title: '实验台上的咖啡渍',
    text: '两只杯子，一杯还温着。杯壁上有口红印。',
    once: true,
    reqFlags: [],
    reqClues: [],
    actions: [
      {
        id: 'sample',
        label: '取一点残留样本',
        cost: 1,
        narrative: '残留的糖分和你上次在自习室闻到的那杯一模一样。',
        effect: { addFlags: ['flag_coffee'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_cctv',
    sceneId: 'lab',
    title: '走廊监控主机',
    text: '监控主机没有关机，指示灯一直在闪。',
    once: true,
    reqFlags: ['flag_accesslog'],
    reqClues: [],
    actions: [
      {
        id: 'export',
        label: '导出 23:50—00:10 片段',
        cost: 2,
        narrative: '画面里两个人先后进了实验室，其中一人的外套和林晓的很像。',
        effect: { addFlags: ['flag_cctv'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_duct',
    sceneId: 'lab',
    title: '通风管道的检修口',
    text: '检修口的螺丝是新拧上去的，边缘有新鲜的划痕。',
    once: true,
    reqFlags: ['flag_cctv'],
    reqClues: [],
    actions: [
      {
        id: 'open',
        label: '拧开检修口',
        cost: 2,
        narrative: '管道里掉出一张便签纸，字迹很急。',
        effect: { addFlags: ['flag_note'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_towerdoor',
    sceneId: 'tower',
    title: '被换掉的门锁',
    text: '锁是新的，锁孔里还留着一点油。',
    once: true,
    reqFlags: ['flag_labkey'],
    reqClues: [],
    actions: [
      {
        id: 'test',
        label: '用老周的钥匙试一下',
        cost: 1,
        narrative: '钥匙转不动——这把新锁的钥匙，不在老周那串上。',
        effect: { addFlags: ['tower_open'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_studentcard',
    sceneId: 'tower',
    title: '天台角落的学生证',
    text: '学生证被压在排水口边，照片上的人笑得很轻。',
    once: true,
    reqFlags: [],
    reqClues: [],
    actions: [
      {
        id: 'take',
        label: '捡起学生证',
        cost: 1,
        narrative: '姓名：林晓。背面用铅笔写着一行字：「如果我没回来，去查 23:52」。',
        effect: { addFlags: ['flag_card'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_phone',
    sceneId: 'tower',
    title: '排水沟里的手机',
    text: '手机屏幕碎了，但还在录音状态。',
    once: true,
    reqFlags: ['flag_card'],
    reqClues: [],
    actions: [
      {
        id: 'play',
        label: '播放录音',
        cost: 2,
        narrative: '录音只有 17 秒，两个人的声音压在风声里。',
        effect: { addFlags: ['flag_phone'], addClues: [], unlockScene: '' }
      }
    ]
  },
  {
    id: 'ev_duty',
    sceneId: 'tower',
    title: '钉在墙上的值班表',
    text: '值班表被人用红笔圈了两个日期，都是周老师的班。',
    once: true,
    reqFlags: [],
    reqClues: [],
    actions: [
      {
        id: 'copy',
        label: '拍下值班表',
        cost: 1,
        narrative: '你拍下值班表，红圈那两天的夜班签名都是同一个笔迹。',
        effect: { addFlags: ['flag_duty'], addClues: [], unlockScene: '' }
      }
    ]
  }
];

export const ENDINGS: EndingDef[] = [
  {
    id: 'ed_true',
    title: '结局 A · 迷雾散去',
    kind: 'true',
    text: '两条关键线索互相咬合：门禁记录证明 23:52 有人同时放行了实验室与天台，录音则证明那晚天台上有两个人。你把证据链摆到周老师面前，他沉默了很久，终于承认是自己把林晓反锁在了天台。'
  },
  {
    id: 'ed_silent',
    title: '结局 B · 沉默的证词',
    kind: 'partial',
    text: '你指认对了人，但手里的证据还差一环。周老师只承认「上去过」，不承认锁门。案子被移交，林晓的家人得到的仍是一句「正在调查」。'
  },
  {
    id: 'ed_wrong',
    title: '结局 C · 错误的指认',
    kind: 'bad',
    text: '你指认的人并不是真正的当事人。那晚的迷雾没有散，反而更浓了——被冤枉的人在走廊里看了你很久，什么也没说。'
  }
];

export const CULPRIT_ID: string = 'su_zhou';
export const TRUE_ENDING_CLUES: string[] = ['cl_access', 'cl_record'];

export function findScene(id: string): SceneDef | undefined {
  return SCENES.find((s: SceneDef) => s.id === id);
}

export function findClue(id: string): ClueDef | undefined {
  return CLUES.find((c: ClueDef) => c.id === id);
}

export function findEvent(id: string): EventDef | undefined {
  return EVENTS.find((e: EventDef) => e.id === id);
}

export function findEnding(id: string): EndingDef | undefined {
  return ENDINGS.find((e: EndingDef) => e.id === id);
}

export function findSuspect(id: string): SuspectDef | undefined {
  return SUSPECTS.find((s: SuspectDef) => s.id === id);
}
