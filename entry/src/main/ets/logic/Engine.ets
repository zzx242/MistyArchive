/**
 * 迷雾档案 · 核心业务规则（纯函数，不依赖 UI 与设备能力）
 * 这一层是单元测试的主要对象：所有规则都可以脱离界面直接调用。
 */
import {
  ActionDef,
  ClueDef,
  CULPRIT_ID,
  EVENTS,
  EventDef,
  CLUES,
  SCENES,
  SceneDef,
  TRUE_ENDING_CLUES,
  findClue,
  findEnding,
  findEvent,
  findScene,
  DEDUCTIONS,
  DeductionDef,
  findDeduction
} from '../model/CaseData';

/** 初始行动点：玩家一共只有 10 点行动力 */
export const INITIAL_AP: number = 10;

/** 存档结构版本，升级数据结构时用于迁移 */
export const SNAPSHOT_VERSION: string = '1.0.0';

/** 一次完整推演的状态快照（不可变用法：每次操作返回新对象） */
export class CaseSnapshot {
  ap: number = INITIAL_AP;
  flags: string[] = [];
  clues: string[] = [];
  doneEvents: string[] = [];
  sceneId: string = 'library';
  endingId: string = '';
  suspectId: string = '';

  clone(): CaseSnapshot {
    const copy = new CaseSnapshot();
    copy.ap = this.ap;
    copy.flags = this.flags.slice();
    copy.clues = this.clues.slice();
    copy.doneEvents = this.doneEvents.slice();
    copy.sceneId = this.sceneId;
    copy.endingId = this.endingId;
    copy.suspectId = this.suspectId;
    return copy;
  }

  hasFlag(flag: string): boolean {
    return this.flags.indexOf(flag) >= 0;
  }

  hasClue(clueId: string): boolean {
    return this.clues.indexOf(clueId) >= 0;
  }

  isFinished(): boolean {
    return this.endingId !== '';
  }
}

/** 业务异常：用于让测试验证异常分支，也便于界面给出提示 */
export class CaseError extends Error {
  code: string;

  constructor(code: string, message: string) {
    super(message);
    this.code = code;
    this.name = 'CaseError';
  }
}

function containsAll(source: string[], required: string[]): boolean {
  for (let i = 0; i < required.length; i++) {
    if (source.indexOf(required[i]) < 0) {
      return false;
    }
  }
  return true;
}

/** 场景是否已解锁：场景的 flag 与 clue 条件必须同时满足 */
export function isSceneAvailable(scene: SceneDef, snap: CaseSnapshot): boolean {
  return containsAll(snap.flags, scene.reqFlags) && containsAll(snap.clues, scene.reqClues);
}

/** 当前已解锁的场景列表 */
export function availableScenes(snap: CaseSnapshot): SceneDef[] {
  return SCENES.filter((s: SceneDef) => isSceneAvailable(s, snap));
}

/** 事件是否可见：属于当前场景、未完成（一次性）且前置条件满足 */
export function isEventVisible(event: EventDef, snap: CaseSnapshot): boolean {
  if (event.sceneId !== snap.sceneId) {
    return false;
  }
  if (event.once && snap.doneEvents.indexOf(event.id) >= 0) {
    return false;
  }
  return containsAll(snap.flags, event.reqFlags) && containsAll(snap.clues, event.reqClues);
}

/** 当前场景下所有可见事件 */
export function visibleEvents(snap: CaseSnapshot): EventDef[] {
  return EVENTS.filter((e: EventDef) => isEventVisible(e, snap));
}

/** 切换场景（未解锁的场景不允许进入） */
export function switchScene(snap: CaseSnapshot, sceneId: string): CaseSnapshot {
  const scene = findScene(sceneId);
  if (scene === undefined) {
    throw new CaseError('SCENE_NOT_FOUND', '场景不存在：' + sceneId);
  }
  if (!isSceneAvailable(scene, snap)) {
    throw new CaseError('SCENE_LOCKED', '场景尚未解锁：' + scene.name);
  }
  const next = snap.clone();
  next.sceneId = sceneId;
  return next;
}

/** 线索解锁判定：条件全满足才进入线索本，已解锁的不会重复添加 */
export function evaluateClues(snap: CaseSnapshot): CaseSnapshot {
  const next = snap.clone();
  for (let i = 0; i < CLUES.length; i++) {
    const clue: ClueDef = CLUES[i];
    if (next.clues.indexOf(clue.id) >= 0) {
      continue;
    }
    if (containsAll(next.flags, clue.reqFlags) && containsAll(next.clues, clue.reqClues)) {
      next.clues.push(clue.id);
    }
  }
  return next;
}

/**
 * 执行一个事件的某个行动。
 * 抛出的 CaseError 覆盖了主要的异常分支：事件不存在、事件不可见、行动点不足、重复触发一次性事件。
 */
export function applyAction(snap: CaseSnapshot, eventId: string, actionId: string): CaseSnapshot {
  if (snap.isFinished()) {
    throw new CaseError('CASE_FINISHED', '案件已经结束，无法继续行动');
  }
  const event = findEvent(eventId);
  if (event === undefined) {
    throw new CaseError('EVENT_NOT_FOUND', '事件不存在：' + eventId);
  }
  if (!isEventVisible(event, snap)) {
    throw new CaseError('EVENT_LOCKED', '事件当前不可调查：' + event.title);
  }
  let action: ActionDef | undefined = undefined;
  for (let i = 0; i < event.actions.length; i++) {
    if (event.actions[i].id === actionId) {
      action = event.actions[i];
      break;
    }
  }
  if (action === undefined) {
    throw new CaseError('ACTION_NOT_FOUND', '行动不存在：' + actionId);
  }
  if (action.cost > snap.ap) {
    throw new CaseError('NO_AP', '行动点不足，需要 ' + action.cost + ' 点，剩余 ' + snap.ap + ' 点');
  }

  const next = snap.clone();
  next.ap = next.ap - action.cost;
  for (let i = 0; i < action.effect.addFlags.length; i++) {
    const flag: string = action.effect.addFlags[i];
    if (next.flags.indexOf(flag) < 0) {
      next.flags.push(flag);
    }
  }
  if (event.once && next.doneEvents.indexOf(event.id) < 0) {
    next.doneEvents.push(event.id);
  }
  return evaluateClues(next);
}

/** 是否已经集齐全部关键证据（用于界面提示与结局判定） */
export function hasFullEvidence(snap: CaseSnapshot): boolean {
  return containsAll(snap.clues, TRUE_ENDING_CLUES);
}

/** 证据链完成度：0—100，报告与界面都用它展示推理进度 */
export function evidenceProgress(snap: CaseSnapshot): number {
  const total: number = CLUES.length;
  if (total === 0) {
    return 0;
  }
  return Math.round((snap.clues.length * 100) / total);
}

/**
 * 结局判定规则：
 * 1) 指认错人  -> 结局 C
 * 2) 指认正确但关键证据不全 -> 结局 B
 * 3) 指认正确且关键证据齐全 -> 结局 A
 */
export function resolveEnding(snap: CaseSnapshot, suspectId: string): string {
  if (suspectId !== CULPRIT_ID) {
    return 'ed_wrong';
  }
  if (!hasFullEvidence(snap)) {
    return 'ed_silent';
  }
  return 'ed_true';
}

/** 提交最终指认，写入结局 */
export function submitJudgement(snap: CaseSnapshot, suspectId: string): CaseSnapshot {
  if (snap.isFinished()) {
    throw new CaseError('CASE_FINISHED', '案件已经结束，不能重复指认');
  }
  const endingId = resolveEnding(snap, suspectId);
  const next = snap.clone();
  next.suspectId = suspectId;
  next.endingId = endingId;
  return next;
}

/** 行动点耗尽：还没有结局时，界面应引导玩家进入最终指认 */
export function isOutOfAp(snap: CaseSnapshot): boolean {
  return snap.ap <= 0;
}

/** 存档的 JSON 结构 */
interface SnapshotDTO {
  version: string;
  ap: number;
  flags: string[];
  clues: string[];
  doneEvents: string[];
  sceneId: string;
  endingId: string;
  suspectId: string;
}

/** 序列化为可持久化的字符串 */
export function serializeSnapshot(snap: CaseSnapshot): string {
  const payload: SnapshotDTO = {
    version: SNAPSHOT_VERSION,
    ap: snap.ap,
    flags: snap.flags,
    clues: snap.clues,
    doneEvents: snap.doneEvents,
    sceneId: snap.sceneId,
    endingId: snap.endingId,
    suspectId: snap.suspectId
  };
  return JSON.stringify(payload);
}

/** 反序列化：字段缺失、类型不符或版本不认识时抛异常，由上层决定回退策略 */
export function deserializeSnapshot(raw: string): CaseSnapshot {
  if (raw === undefined || raw === null || raw.length === 0) {
    throw new CaseError('SNAPSHOT_EMPTY', '存档内容为空');
  }
  let dto: SnapshotDTO;
  try {
    dto = JSON.parse(raw) as SnapshotDTO;
  } catch (e) {
    throw new CaseError('SNAPSHOT_BROKEN', '存档不是合法 JSON');
  }
  if (dto.version !== SNAPSHOT_VERSION) {
    throw new CaseError('SNAPSHOT_VERSION', '存档版本不匹配：' + dto.version);
  }
  const snap = new CaseSnapshot();
  snap.ap = dto.ap;
  snap.flags = dto.flags.slice();
  snap.clues = dto.clues.slice();
  snap.doneEvents = dto.doneEvents.slice();
  snap.sceneId = dto.sceneId;
  snap.endingId = dto.endingId;
  snap.suspectId = dto.suspectId;
  if (typeof snap.ap !== 'number' || isNaN(snap.ap) || snap.ap < 0) {
    throw new CaseError('SNAPSHOT_INVALID', '行动点字段非法');
  }
  if (findScene(snap.sceneId) === undefined) {
    throw new CaseError('SNAPSHOT_INVALID', '场景字段非法');
  }
  if (snap.endingId !== '' && findEnding(snap.endingId) === undefined) {
    throw new CaseError('SNAPSHOT_INVALID', '结局字段非法');
  }
  return snap;
}

/** 给界面用的线索名称，未知线索也能安全展示 */
export function clueTitle(clueId: string): string {
  const clue = findClue(clueId);
  return clue === undefined ? clueId : clue.title;
}

/** 验证一条推理命题：返回仍然缺失的线索 id，空数组表示条件已满足 */
export function missingCluesFor(snap: CaseSnapshot, deductionId: string): string[] {
  const deduction: DeductionDef | undefined = findDeduction(deductionId);
  if (deduction === undefined) {
    throw new CaseError('DEDUCTION_NOT_FOUND', '推理命题不存在：' + deductionId);
  }
  return deduction.reqClues.filter((clueId: string) => !snap.hasClue(clueId));
}

/** 推理命题是否已被证实 */
export function isDeductionProven(snap: CaseSnapshot, deductionId: string): boolean {
  return missingCluesFor(snap, deductionId).length === 0;
}

/** 已证实的推理命题数量，用于界面展示推理进度 */
export function provenDeductionCount(snap: CaseSnapshot): number {
  return DEDUCTIONS.filter((d: DeductionDef) => isDeductionProven(snap, d.id)).length;
}
