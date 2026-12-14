/**
 * 案件状态仓库：把纯逻辑层包装成界面可用的服务。
 * 每个操作都会立刻落盘，保证进程被杀后还能接着玩。
 */
import { CaseSnapshot, CaseError, applyAction, deserializeSnapshot, serializeSnapshot, submitJudgement, switchScene } from '../logic/Engine';
import { MemoryStorage, SnapshotStorage } from '../service/Storage';

export class CaseStore {
  private static instance: CaseStore | undefined = undefined;

  private storage: SnapshotStorage = new MemoryStorage();
  private snap: CaseSnapshot = new CaseSnapshot();
  private lastMessage: string = '';
  private initialized: boolean = false;

  static get(): CaseStore {
    if (CaseStore.instance === undefined) {
      CaseStore.instance = new CaseStore();
    }
    return CaseStore.instance;
  }

  /** 由 EntryAbility 注入真实存储 */
  init(storage: SnapshotStorage): void {
    this.storage = storage;
    this.initialized = true;
  }

  isInitialized(): boolean {
    return this.initialized;
  }

  snapshot(): CaseSnapshot {
    return this.snap;
  }

  message(): string {
    return this.lastMessage;
  }

  /** 启动时读档：存档损坏或版本不符时安全回退到新案件，不让应用崩溃 */
  async restore(): Promise<boolean> {
    try {
      const raw = await this.storage.load();
      if (raw.length === 0) {
        this.snap = new CaseSnapshot();
        return false;
      }
      this.snap = deserializeSnapshot(raw);
      this.lastMessage = '已恢复上次的推理进度';
      return true;
    } catch (e) {
      this.snap = new CaseSnapshot();
      this.lastMessage = '存档不可用，已开始新的案件';
      await this.storage.clear();
      return false;
    }
  }

  private async persist(): Promise<void> {
    try {
      await this.storage.save(serializeSnapshot(this.snap));
    } catch (e) {
      this.lastMessage = '进度保存失败，请检查存储空间';
    }
  }

  async act(eventId: string, actionId: string): Promise<boolean> {
    try {
      this.snap = applyAction(this.snap, eventId, actionId);
      this.lastMessage = '';
      await this.persist();
      return true;
    } catch (e) {
      const err = e as CaseError;
      this.lastMessage = err.message;
      return false;
    }
  }

  async moveTo(sceneId: string): Promise<boolean> {
    try {
      this.snap = switchScene(this.snap, sceneId);
      this.lastMessage = '';
      await this.persist();
      return true;
    } catch (e) {
      const err = e as CaseError;
      this.lastMessage = err.message;
      return false;
    }
  }

  async judge(suspectId: string): Promise<boolean> {
    try {
      this.snap = submitJudgement(this.snap, suspectId);
      this.lastMessage = '';
      await this.persist();
      return true;
    } catch (e) {
      const err = e as CaseError;
      this.lastMessage = err.message;
      return false;
    }
  }

  async reset(): Promise<void> {
    this.snap = new CaseSnapshot();
    this.lastMessage = '';
    await this.storage.clear();
  }
}
