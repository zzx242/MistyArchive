import { describe, beforeEach, it, expect } from '@ohos/hypium';
import {
  CaseError,
  CaseSnapshot,
  INITIAL_AP,
  applyAction,
  deserializeSnapshot,
  evaluateClues,
  evidenceProgress,
  hasFullEvidence,
  isDeductionProven,
  isEventVisible,
  isSceneAvailable,
  missingCluesFor,
  provenDeductionCount,
  resolveEnding,
  serializeSnapshot,
  submitJudgement,
  switchScene
} from '../main/ets/logic/Engine';
import { findEvent, findScene } from '../main/ets/model/CaseData';
import { CaseStore } from '../main/ets/store/CaseStore';
import { SnapshotStorage } from '../main/ets/service/Storage';

/** Mock 存储：替代 Preferences，让存档逻辑可以在没有设备的环境里被验证 */
class MockStorage implements SnapshotStorage {
  value: string = '';
  savedTimes: number = 0;
  cleared: boolean = false;

  async load(): Promise<string> {
    return this.value;
  }

  async save(raw: string): Promise<void> {
    this.value = raw;
    this.savedTimes = this.savedTimes + 1;
  }

  async clear(): Promise<void> {
    this.value = '';
    this.cleared = true;
  }
}

function baseSnap(): CaseSnapshot {
  return new CaseSnapshot();
}

export default function localUnitTest() {
  describe('迷雾档案核心规则测试', () => {
    let snap: CaseSnapshot = new CaseSnapshot();

    beforeEach(() => {
      snap = baseSnap();
    });

    // 1. 正常路径：两个前置条件都满足，双条件线索解锁
    it('normal_unlockDoubleConditionClue', 0, () => {
      snap.flags = ['flag_accesslog', 'flag_duty'];
      const next = evaluateClues(snap);
      expect(next.hasClue('cl_access')).assertTrue();
      expect(next.clues.length).assertEqual(1);
    });

    // 2. 边界：只满足其中一个条件时，线索必须保持锁定
    it('boundary_halfConditionNotEnough', 0, () => {
      snap.flags = ['flag_accesslog'];
      const next = evaluateClues(snap);
      expect(next.hasClue('cl_access')).assertFalse();
      expect(next.clues.length).assertEqual(0);
    });

    // 3. 边界：行动点刚好等于消耗，允许执行且归零
    it('boundary_apExactlyEnough', 0, () => {
      snap.sceneId = 'lab';
      snap.ap = 1;
      const next = applyAction(snap, 'ev_accesslog', 'dump');
      expect(next.ap).assertEqual(0);
      expect(next.hasFlag('flag_accesslog')).assertTrue();
    });

    // 4. 异常：行动点不足时必须抛出 NO_AP，而不是静默扣成负数
    it('exception_notEnoughAp', 0, () => {
      snap.sceneId = 'lab';
      snap.flags = ['flag_accesslog'];
      snap.ap = 1;
      let code = '';
      try {
        applyAction(snap, 'ev_cctv', 'export');
      } catch (e) {
        code = (e as CaseError).code;
      }
      expect(code).assertEqual('NO_AP');
      expect(snap.ap).assertEqual(1);
    });

    // 5. 异常：一次性事件调查过之后不可重复触发
    it('exception_repeatOnceEvent', 0, () => {
      snap.sceneId = 'lab';
      const first = applyAction(snap, 'ev_accesslog', 'dump');
      let code = '';
      try {
        applyAction(first, 'ev_accesslog', 'dump');
      } catch (e) {
        code = (e as CaseError).code;
      }
      expect(code).assertEqual('EVENT_LOCKED');
    });

    // 6. 异常：场景未解锁时不能进入（钟楼需要 flag_warned + 耳机线索）
    it('exception_sceneLocked', 0, () => {
      const tower = findScene('tower');
      expect(tower === undefined).assertFalse();
      if (tower !== undefined) {
        expect(isSceneAvailable(tower, snap)).assertFalse();
        let code = '';
        try {
          switchScene(snap, 'tower');
        } catch (e) {
          code = (e as CaseError).code;
        }
        expect(code).assertEqual('SCENE_LOCKED');
      }
    });

    // 7. 正常路径：事件可见性受前置 flag 控制
    it('normal_eventVisibilityByFlag', 0, () => {
      const cctv = findEvent('ev_cctv');
      expect(cctv === undefined).assertFalse();
      if (cctv !== undefined) {
        snap.sceneId = 'lab';
        expect(isEventVisible(cctv, snap)).assertFalse();
        snap.flags = ['flag_accesslog'];
        expect(isEventVisible(cctv, snap)).assertTrue();
      }
    });

    // 8. 结局分支：错人 / 缺证据 / 证据齐全
    it('normal_threeEndings', 0, () => {
      const wrong = resolveEnding(snap, 'su_chen');
      expect(wrong).assertEqual('ed_wrong');
      const silent = resolveEnding(snap, 'su_zhou');
      expect(silent).assertEqual('ed_silent');
      snap.clues = ['cl_access', 'cl_record'];
      expect(hasFullEvidence(snap)).assertTrue();
      expect(evidenceProgress(snap)).assertEqual(33);
      expect(resolveEnding(snap, 'su_zhou')).assertEqual('ed_true');
    });

    // 9. 持久化：序列化 → 反序列化后状态完全一致
    it('normal_serializeRoundTrip', 0, () => {
      snap.ap = 6;
      snap.flags = ['flag_roster', 'flag_accesslog'];
      snap.clues = ['cl_roster'];
      snap.doneEvents = ['ev_roster'];
      snap.sceneId = 'lab';
      const raw = serializeSnapshot(snap);
      const restored = deserializeSnapshot(raw);
      expect(restored.ap).assertEqual(6);
      expect(restored.flags.length).assertEqual(2);
      expect(restored.clues[0]).assertEqual('cl_roster');
      expect(restored.sceneId).assertEqual('lab');
    });

    // 10. 异常：损坏存档必须抛错，由上层回退到新案件
    it('exception_brokenSnapshot', 0, () => {
      let code = '';
      try {
        deserializeSnapshot('{"version":"9.9.9","ap":1}');
      } catch (e) {
        code = (e as CaseError).code;
      }
      expect(code).assertEqual('SNAPSHOT_VERSION');
      let brokenCode = '';
      try {
        deserializeSnapshot('not-a-json');
      } catch (e) {
        brokenCode = (e as CaseError).code;
      }
      expect(brokenCode).assertEqual('SNAPSHOT_BROKEN');
    });

    // 11. Mock 存储：仓库层写入后能读回，清空后回到初始状态
    it('mock_storagePersistAndRestore', 0, async () => {
      const mock = new MockStorage();
      const store = new CaseStore();
      store.init(mock);
      expect(store.snapshot().ap).assertEqual(INITIAL_AP);
      await store.act('ev_earphone', 'pick');
      expect(mock.savedTimes).assertEqual(1);
      const restoredStore = new CaseStore();
      restoredStore.init(mock);
      const restored = await restoredStore.restore();
      expect(restored).assertTrue();
      expect(restoredStore.snapshot().hasFlag('flag_earphone')).assertTrue();
      expect(restoredStore.snapshot().ap).assertEqual(INITIAL_AP - 1);
      await restoredStore.reset();
      expect(mock.cleared).assertTrue();
    });

    // 12. 正常路径：完整流程推进到结局，行动点与线索同步变化
    it('normal_fullFlowToEnding', 0, () => {
      let s = new CaseSnapshot();
      s = applyAction(s, 'ev_roster', 'read');
      s = applyAction(s, 'ev_earphone', 'pick');
      s = applyAction(s, 'ev_zhou', 'push');
      s = applyAction(s, 'ev_shelf', 'check');
      expect(s.hasFlag('flag_lab_access')).assertTrue();
      s = switchScene(s, 'lab');
      s = applyAction(s, 'ev_accesslog', 'dump');
      expect(s.hasClue('cl_record') === false).assertTrue();
      s = applyAction(s, 'ev_cctv', 'export');
      expect(s.hasClue('cl_record')).assertTrue();
      s = switchScene(s, 'tower');
      s = applyAction(s, 'ev_duty', 'copy');
      expect(s.hasClue('cl_access')).assertTrue();
      const end = submitJudgement(s, 'su_zhou');
      expect(end.endingId).assertEqual('ed_true');
      expect(end.isFinished()).assertTrue();
    });

    // 13. 正常：推理命题的线索齐了才成立
    it('normal_deductionProven', 0, () => {
      snap.clues = ['cl_record'];
      expect(isDeductionProven(snap, 'd_two')).assertTrue();
      expect(missingCluesFor(snap, 'd_two').length).assertEqual(0);
      expect(provenDeductionCount(snap)).assertEqual(1);
    });

    // 14. 异常：双线索命题只满足一条 / 命题 id 不存在
    it('exception_deductionMissing', 0, () => {
      snap.clues = ['cl_ticket'];
      expect(isDeductionProven(snap, 'd_locker')).assertFalse();
      expect(missingCluesFor(snap, 'd_locker')[0]).assertEqual('cl_note');
      let code = '';
      try {
        missingCluesFor(snap, 'd_unknown');
      } catch (e) {
        code = (e as CaseError).code;
      }
      expect(code).assertEqual('DEDUCTION_NOT_FOUND');
    });

    // 15. 正常：老周可以连着问两次，两个分支的 flag 都能拿到（防止出现死分支）
    it('normal_zhouRepeatable', 0, () => {
      let s = applyAction(new CaseSnapshot(), 'ev_roster', 'read');
      s = applyAction(s, 'ev_zhou', 'push');
      let error = '';
      try {
        s = applyAction(s, 'ev_zhou', 'ask');
      } catch (e) {
        error = (e as CaseError).code;
      }
      expect(error).assertEqual('');
      expect(s.hasFlag('flag_warned')).assertTrue();
      expect(s.hasFlag('flag_labkey')).assertTrue();
    });

    // 16. 正常：按交付说明里的通关路线走，8 点行动力拿到两条关键线索并走到结局 A
    it('normal_walkthroughEndingA', 0, () => {
      let s = new CaseSnapshot();
      s = applyAction(s, 'ev_roster', 'read');
      s = applyAction(s, 'ev_earphone', 'pick');
      s = applyAction(s, 'ev_zhou', 'push');
      s = applyAction(s, 'ev_shelf', 'check');
      s = switchScene(s, 'lab');
      s = applyAction(s, 'ev_accesslog', 'dump');
      s = applyAction(s, 'ev_cctv', 'export');
      expect(s.hasClue('cl_record')).assertTrue();
      s = switchScene(s, 'tower');
      s = applyAction(s, 'ev_duty', 'copy');
      expect(s.hasClue('cl_access')).assertTrue();
      expect(s.ap).assertEqual(2);
      expect(isDeductionProven(s, 'd_tower')).assertTrue();
      expect(isDeductionProven(s, 'd_two')).assertTrue();
      const end = submitJudgement(s, 'su_zhou');
      expect(end.endingId).assertEqual('ed_true');
    });
  });
}
