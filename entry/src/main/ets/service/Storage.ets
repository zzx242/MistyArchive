/**
 * 持久化层：用 Preferences 保存一局完整状态。
 * 为了可测试，这里只暴露 SnapshotStorage 接口，界面与业务逻辑都只依赖接口，
 * 单元测试用 MockStorage 替换即可，不依赖真实设备。
 */
import { preferences } from '@kit.ArkData';
import { common } from '@kit.AbilityKit';

export const STORE_NAME: string = 'misty_archive_store';
export const KEY_SNAPSHOT: string = 'case_snapshot';

export interface SnapshotStorage {
  load(): Promise<string>;

  save(raw: string): Promise<void>;

  clear(): Promise<void>;
}

/** 真实设备上的 Preferences 实现（进程被杀后数据仍在） */
export class PreferencesStorage implements SnapshotStorage {
  private context: common.UIAbilityContext;
  private prefs: preferences.Preferences | undefined = undefined;

  constructor(context: common.UIAbilityContext) {
    this.context = context;
  }

  private async ensurePrefs(): Promise<preferences.Preferences> {
    if (this.prefs === undefined) {
      const options: preferences.Options = { name: STORE_NAME };
      this.prefs = await preferences.getPreferences(this.context, options);
    }
    return this.prefs;
  }

  async load(): Promise<string> {
    const store = await this.ensurePrefs();
    const value = await store.get(KEY_SNAPSHOT, '');
    return value as string;
  }

  async save(raw: string): Promise<void> {
    const store = await this.ensurePrefs();
    await store.put(KEY_SNAPSHOT, raw);
    await store.flush();
  }

  async clear(): Promise<void> {
    const store = await this.ensurePrefs();
    await store.delete(KEY_SNAPSHOT);
    await store.flush();
  }
}

/** 内存实现：没有设备能力时（预览、测试）也能跑通完整流程 */
export class MemoryStorage implements SnapshotStorage {
  private value: string = '';

  async load(): Promise<string> {
    return this.value;
  }

  async save(raw: string): Promise<void> {
    this.value = raw;
  }

  async clear(): Promise<void> {
    this.value = '';
  }
}
