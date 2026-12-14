/**
 * 迷雾档案 · 主界面
 * 单页面 + 视图状态机（home / explore / event / clues / final / ending），
 * 所有业务判断都调用 logic/Engine 里的纯函数，界面只负责展示与转发操作。
 */
import {
  ActionDef,
  CLUES,
  ClueDef,
  DEDUCTIONS,
  DeductionDef,
  EventDef,
  SCENES,
  SUSPECTS,
  SceneDef,
  SuspectDef,
  findEnding,
  findEvent
} from '../model/CaseData';
import {
  CaseSnapshot,
  INITIAL_AP,
  availableScenes,
  evidenceProgress,
  hasFullEvidence,
  isOutOfAp,
  missingCluesFor,
  provenDeductionCount,
  visibleEvents
} from '../logic/Engine';
import { CaseStore } from '../store/CaseStore';

const COLOR_BG: string = '#0F1116';
const COLOR_CARD: string = '#181B22';
const COLOR_CARD_ALT: string = '#1F232C';
const COLOR_TEXT: string = '#E6E8EB';
const COLOR_MUTED: string = '#9AA0A6';
const COLOR_ACCENT: string = '#E8B04B';
const COLOR_DANGER: string = '#E06C6C';

@Entry
@Component
struct Index {
  @State snap: CaseSnapshot = new CaseSnapshot();
  @State view: string = 'home';
  @State message: string = '';
  @State activeEventId: string = '';
  @State pickedSuspect: string = '';
  @State busy: boolean = false;
  private store: CaseStore = CaseStore.get();

  aboutToAppear(): void {
    this.loadProgress();
  }

  private async loadProgress(): Promise<void> {
    const restored = await this.store.restore();
    this.snap = this.store.snapshot();
    this.message = this.store.message();
    this.view = restored ? 'explore' : 'home';
  }

  private refresh(): void {
    this.snap = this.store.snapshot();
    this.message = this.store.message();
  }

  private async onAction(eventId: string, actionId: string): Promise<void> {
    if (this.busy) {
      return;
    }
    this.busy = true;
    const ok = await this.store.act(eventId, actionId);
    this.refresh();
    this.busy = false;
    if (ok) {
      this.activeEventId = '';
      this.view = 'explore';
    }
  }

  private async onScene(sceneId: string): Promise<void> {
    const ok = await this.store.moveTo(sceneId);
    this.refresh();
    if (ok) {
      this.view = 'explore';
    }
  }

  private async onJudge(): Promise<void> {
    if (this.pickedSuspect.length === 0) {
      this.message = '先选一个你要指认的人';
      return;
    }
    const ok = await this.store.judge(this.pickedSuspect);
    this.refresh();
    if (ok) {
      this.view = 'ending';
    }
  }

  private async onReset(): Promise<void> {
    await this.store.reset();
    this.refresh();
    this.pickedSuspect = '';
    this.activeEventId = '';
    this.view = 'home';
  }

  @Builder
  Header() {
    Column() {
      Row() {
        Text('迷雾档案')
          .fontSize(22)
          .fontWeight(FontWeight.Bold)
          .fontColor(COLOR_ACCENT)
        Blank()
        Text(`行动点 ${this.snap.ap}/${INITIAL_AP}`)
          .fontSize(13)
          .fontColor(this.snap.ap <= 2 ? COLOR_DANGER : COLOR_MUTED)
      }
      .width('100%')

      Row() {
        Text(`证据完整度 ${evidenceProgress(this.snap)}%`)
          .fontSize(12)
          .fontColor(COLOR_MUTED)
        Blank()
        Text(hasFullEvidence(this.snap) ? '关键证据已集齐' : '关键证据不足')
          .fontSize(12)
          .fontColor(hasFullEvidence(this.snap) ? COLOR_ACCENT : COLOR_MUTED)
      }
      .width('100%')
      .margin({ top: 6 })

      Progress({ value: evidenceProgress(this.snap), total: 100, type: ProgressType.Linear })
        .color(COLOR_ACCENT)
        .backgroundColor('#2A2F3A')
        .height(4)
        .margin({ top: 8 })
    }
    .padding({ left: 20, right: 20, top: 16, bottom: 12 })
  }

  @Builder
  MessageBar() {
    if (this.message.length > 0) {
      Text(this.message)
        .fontSize(13)
        .fontColor('#F0C674')
        .width('100%')
        .padding({ left: 14, right: 14, top: 8, bottom: 8 })
        .backgroundColor('#2B2418')
        .borderRadius(8)
        .margin({ left: 20, right: 20, bottom: 8 })
    }
  }

  @Builder
  HomeView() {
    Column() {
      Text('案件简报')
        .fontSize(18)
        .fontWeight(FontWeight.Medium)
        .fontColor(COLOR_TEXT)
        .width('100%')
      Text('23:52，物理系大三学生林晓在实验楼三层失踪。监控在那一刻断了两分钟，天台的门锁被人换过。' +
        '你只有 10 点行动力，在三个场景里搜集线索、拼出证据链，并在最后指认真正的当事人。')
        .fontSize(14)
        .fontColor(COLOR_MUTED)
        .lineHeight(24)
        .margin({ top: 10 })

      Column() {
        Text('玩法').fontSize(14).fontColor(COLOR_ACCENT).width('100%')
        Text('· 每个行动消耗 1—2 点行动力，用光后只能进入最终指认')
          .fontSize(13).fontColor(COLOR_MUTED).lineHeight(22).width('100%').textAlign(TextAlign.Start)
        Text('· 两条关键线索各有 2 个前置条件，缺一不可')
          .fontSize(13).fontColor(COLOR_MUTED).lineHeight(22).width('100%').textAlign(TextAlign.Start)
        Text('· 进度会自动保存，退出应用再进来可以接着推理')
          .fontSize(13).fontColor(COLOR_MUTED).lineHeight(22).width('100%').textAlign(TextAlign.Start)
      }
      .width('100%')
      .padding(16)
      .backgroundColor(COLOR_CARD)
      .borderRadius(12)
      .margin({ top: 18 })

      Button('开始调查')
        .width('100%')
        .height(46)
        .backgroundColor(COLOR_ACCENT)
        .fontColor('#1A1A1A')
        .fontSize(16)
        .margin({ top: 24 })
        .onClick(() => {
          this.view = 'explore';
        })
    }
    .padding({ left: 20, right: 20 })
  }

  @Builder
  SceneTabs() {
    Row() {
      ForEach(availableScenes(this.snap), (scene: SceneDef) => {
        Text(scene.name)
          .fontSize(13)
          .fontColor(scene.id === this.snap.sceneId ? '#1A1A1A' : COLOR_MUTED)
          .backgroundColor(scene.id === this.snap.sceneId ? COLOR_ACCENT : COLOR_CARD_ALT)
          .padding({ left: 12, right: 12, top: 7, bottom: 7 })
          .borderRadius(14)
          .margin({ right: 8 })
          .onClick(() => {
            this.onScene(scene.id);
          })
      }, (scene: SceneDef) => scene.id)
    }
    .width('100%')
    .margin({ bottom: 12 })
  }

  @Builder
  EventCard(event: EventDef) {
    Column() {
      Row() {
        Text(event.title)
          .fontSize(16)
          .fontColor(COLOR_TEXT)
          .fontWeight(FontWeight.Medium)
        Blank()
        Text(`消耗 ${event.actions[0].cost}`)
          .fontSize(11)
          .fontColor(COLOR_MUTED)
      }
      .width('100%')
      Text(event.text)
        .fontSize(13)
        .fontColor(COLOR_MUTED)
        .lineHeight(21)
        .margin({ top: 6 })
    }
    .width('100%')
    .padding(14)
    .backgroundColor(COLOR_CARD)
    .borderRadius(12)
    .margin({ bottom: 10 })
    .onClick(() => {
      this.activeEventId = event.id;
      this.view = 'event';
    })
  }

  @Builder
  ExploreView() {
    Column() {
      this.SceneTabs()
      Text(this.currentSceneIntro())
        .fontSize(13)
        .fontColor(COLOR_MUTED)
        .lineHeight(22)
        .width('100%')
        .margin({ bottom: 14 })
      if (visibleEvents(this.snap).length === 0) {
        Text('这个场景暂时没有新的调查点，换一个场景，或者直接进入最终指认。')
          .fontSize(13)
          .fontColor(COLOR_MUTED)
          .width('100%')
          .padding(16)
          .backgroundColor(COLOR_CARD)
          .borderRadius(12)
      }
      ForEach(visibleEvents(this.snap), (event: EventDef) => {
        this.EventCard(event)
      }, (event: EventDef) => event.id)
      if (isOutOfAp(this.snap)) {
        Text('行动点已经用完，只能做最终指认了。')
          .fontSize(13)
          .fontColor(COLOR_DANGER)
          .margin({ top: 6 })
      }
    }
    .padding({ left: 20, right: 20 })
  }

  @Builder
  EventView() {
    Column() {
      if (this.activeEvent() !== undefined) {
        Text(this.activeEventText('title'))
          .fontSize(20)
          .fontWeight(FontWeight.Bold)
          .fontColor(COLOR_TEXT)
          .width('100%')
        Text(this.activeEventText('text'))
          .fontSize(14)
          .fontColor(COLOR_MUTED)
          .lineHeight(24)
          .margin({ top: 12, bottom: 6 })
        ForEach(this.activeActions(), (action: ActionDef) => {
          Button(action.label)
            .width('100%')
            .height(44)
            .backgroundColor(COLOR_CARD_ALT)
            .fontColor(COLOR_TEXT)
            .fontSize(14)
            .margin({ top: 10 })
            .onClick(() => {
              this.onAction(this.activeEventId, action.id);
            })
        }, (action: ActionDef) => action.id)
        Button('返回场景')
          .width('100%')
          .height(42)
          .backgroundColor(Color.Transparent)
          .fontColor(COLOR_MUTED)
          .fontSize(14)
          .margin({ top: 14 })
          .onClick(() => {
            this.activeEventId = '';
            this.view = 'explore';
          })
      }
    }
    .padding({ left: 20, right: 20 })
  }

  @Builder
  CluesView() {
    Column() {
      Text(`线索本 · ${this.snap.clues.length}/${CLUES.length}`)
        .fontSize(18)
        .fontWeight(FontWeight.Medium)
        .fontColor(COLOR_TEXT)
        .width('100%')
        .margin({ bottom: 12 })
      ForEach(this.allClues(), (clue: ClueDef) => {
        Column() {
          Row() {
            Text(clue.title)
              .fontSize(15)
              .fontColor(this.snap.hasClue(clue.id) ? COLOR_TEXT : COLOR_MUTED)
            Blank()
            Text(clue.key ? '关键' : '辅助')
              .fontSize(11)
              .fontColor(clue.key ? COLOR_ACCENT : COLOR_MUTED)
          }
          .width('100%')
          if (this.snap.hasClue(clue.id)) {
            Text(clue.text)
              .fontSize(13)
              .fontColor(COLOR_MUTED)
              .lineHeight(21)
              .margin({ top: 6 })
          } else {
            Text(`未解锁 · 需要 ${clue.reqFlags.length + clue.reqClues.length} 个前置条件同时满足`)
              .fontSize(12)
              .fontColor('#6B7280')
              .margin({ top: 6 })
          }
        }
        .width('100%')
        .padding(14)
        .backgroundColor(COLOR_CARD)
        .borderRadius(12)
        .margin({ bottom: 10 })
      }, (clue: ClueDef) => clue.id)
    }
    .padding({ left: 20, right: 20 })
  }

  @Builder
  FinalView() {
    Column() {
      Text('最终指认')
        .fontSize(20)
        .fontWeight(FontWeight.Bold)
        .fontColor(COLOR_TEXT)
        .width('100%')
      Text(`你已收集 ${this.snap.clues.length} 条线索，证据完整度 ${evidenceProgress(this.snap)}%。选一个人，把案子交出去。`)
        .fontSize(13)
        .fontColor(COLOR_MUTED)
        .lineHeight(22)
        .margin({ top: 8, bottom: 14 })
      ForEach(SUSPECTS, (suspect: SuspectDef) => {
        Column() {
          Text(suspect.name)
            .fontSize(16)
            .fontColor(COLOR_TEXT)
          Text(suspect.role)
            .fontSize(12)
            .fontColor(COLOR_MUTED)
            .margin({ top: 4 })
        }
        .width('100%')
        .padding(14)
        .backgroundColor(this.pickedSuspect === suspect.id ? '#3A3020' : COLOR_CARD)
        .borderRadius(12)
        .border({ width: 1, color: this.pickedSuspect === suspect.id ? COLOR_ACCENT : '#00000000' })
        .margin({ bottom: 10 })
        .onClick(() => {
          this.pickedSuspect = suspect.id;
        })
      }, (suspect: SuspectDef) => suspect.id)
      Button('提交指认')
        .width('100%')
        .height(46)
        .backgroundColor(COLOR_ACCENT)
        .fontColor('#1A1A1A')
        .fontSize(16)
        .margin({ top: 8 })
        .onClick(() => {
          this.onJudge();
        })
    }
    .padding({ left: 20, right: 20 })
  }

  @Builder
  EndingView() {
    Column() {
      Text(this.endingTitle())
        .fontSize(22)
        .fontWeight(FontWeight.Bold)
        .fontColor(COLOR_ACCENT)
        .width('100%')
      Text(this.endingText())
        .fontSize(14)
        .fontColor(COLOR_TEXT)
        .lineHeight(26)
        .margin({ top: 16 })
      Text(`本局线索 ${this.snap.clues.length}/${CLUES.length} · 剩余行动点 ${this.snap.ap}`)
        .fontSize(12)
        .fontColor(COLOR_MUTED)
        .margin({ top: 18 })
      Button('再来一局')
        .width('100%')
        .height(46)
        .backgroundColor(COLOR_ACCENT)
        .fontColor('#1A1A1A')
        .fontSize(16)
        .margin({ top: 24 })
        .onClick(() => {
          this.onReset();
        })
    }
    .padding({ left: 20, right: 20 })
  }

  @Builder
  DeduceView() {
    Column() {
      Text(`推理验证 · ${provenDeductionCount(this.snap)}/${DEDUCTIONS.length} 条成立`)
        .fontSize(18)
        .fontWeight(FontWeight.Medium)
        .fontColor(COLOR_TEXT)
        .width('100%')
        .margin({ bottom: 6 })
      Text('每条命题都绑定若干线索，线索没集齐时命题不成立，指认时也不会被采信。')
        .fontSize(12)
        .fontColor(COLOR_MUTED)
        .lineHeight(20)
        .margin({ bottom: 14 })
      ForEach(DEDUCTIONS, (item: DeductionDef) => {
        Column() {
          Row() {
            Text(item.title)
              .fontSize(15)
              .fontColor(COLOR_TEXT)
              .layoutWeight(1)
            Text(missingCluesFor(this.snap, item.id).length === 0 ? '成立' : '证据不足')
              .fontSize(12)
              .fontColor(missingCluesFor(this.snap, item.id).length === 0 ? COLOR_ACCENT : COLOR_DANGER)
          }
          .width('100%')
          Text(item.detail)
            .fontSize(12)
            .fontColor(COLOR_MUTED)
            .lineHeight(20)
            .margin({ top: 6 })
          if (missingCluesFor(this.snap, item.id).length > 0) {
            Text(`还缺：${this.missingTitles(item.reqClues)}`)
              .fontSize(12)
              .fontColor('#C9A227')
              .margin({ top: 6 })
          }
        }
        .width('100%')
        .padding(14)
        .backgroundColor(COLOR_CARD)
        .borderRadius(12)
        .margin({ bottom: 10 })
      }, (item: DeductionDef) => item.id)
      Text('提示：第一条与第二条都成立时，指认才可能走到结局 A。')
        .fontSize(12)
        .fontColor(COLOR_MUTED)
        .margin({ top: 6 })
    }
    .padding({ left: 20, right: 20 })
  }

  @Builder
  Footer() {
    if (this.view !== 'ending') {
      Row() {
        Button('探索')
          .layoutWeight(1)
          .height(40)
          .padding(0)
          .backgroundColor(COLOR_CARD_ALT)
          .fontColor(COLOR_TEXT)
          .fontSize(13)
          .onClick(() => {
            this.view = 'explore';
          })
        Button('线索本')
          .layoutWeight(1)
          .height(40)
          .padding(0)
          .backgroundColor(COLOR_CARD_ALT)
          .fontColor(COLOR_TEXT)
          .fontSize(13)
          .margin({ left: 6 })
          .onClick(() => {
            this.view = 'clues';
          })
        Button('推理')
          .layoutWeight(1)
          .height(40)
          .padding(0)
          .backgroundColor(COLOR_CARD_ALT)
          .fontColor(COLOR_TEXT)
          .fontSize(13)
          .margin({ left: 6 })
          .onClick(() => {
            this.view = 'deduce';
          })
        Button('指认')
          .layoutWeight(1)
          .height(40)
          .padding(0)
          .backgroundColor(COLOR_CARD_ALT)
          .fontColor(COLOR_TEXT)
          .fontSize(13)
          .margin({ left: 6 })
          .onClick(() => {
            this.view = 'final';
          })
        Button('重开')
          .width(50)
          .height(40)
          .padding(0)
          .backgroundColor(Color.Transparent)
          .fontColor(COLOR_MUTED)
          .fontSize(13)
          .margin({ left: 4 })
          .onClick(() => {
            this.onReset();
          })
      }
      .padding({ left: 16, right: 16, top: 8, bottom: 12 })
    }
  }

  private currentSceneIntro(): string {
    const scene = SCENES.find((s: SceneDef) => s.id === this.snap.sceneId);
    return scene === undefined ? '' : scene.intro;
  }

  private activeEvent(): EventDef | undefined {
    return findEvent(this.activeEventId);
  }

  private activeActions(): ActionDef[] {
    const event = this.activeEvent();
    return event === undefined ? [] : event.actions;
  }

  private activeEventText(field: string): string {
    const event = this.activeEvent();
    if (event === undefined) {
      return '';
    }
    return field === 'title' ? event.title : event.text;
  }

  private allClues(): ClueDef[] {
    return CLUES;
  }

  private missingTitles(clueIds: string[]): string {
    const names: string[] = [];
    for (let i = 0; i < clueIds.length; i++) {
      const found = CLUES.find((c: ClueDef) => c.id === clueIds[i]);
      if (found !== undefined) {
        names.push(found.title);
      }
    }
    return names.join('、');
  }

  private endingTitle(): string {
    const ending = findEnding(this.snap.endingId);
    return ending === undefined ? '案件结束' : ending.title;
  }

  private endingText(): string {
    const ending = findEnding(this.snap.endingId);
    return ending === undefined ? '' : ending.text;
  }

  build() {
    Column() {
      this.Header()
      this.MessageBar()
      Scroll() {
        Column() {
          if (this.view === 'home') {
            this.HomeView()
          } else if (this.view === 'explore') {
            this.ExploreView()
          } else if (this.view === 'event') {
            this.EventView()
          } else if (this.view === 'clues') {
            this.CluesView()
          } else if (this.view === 'deduce') {
            this.DeduceView()
          } else if (this.view === 'final') {
            this.FinalView()
          } else {
            this.EndingView()
          }
        }
        .width('100%')
        .padding({ bottom: 20 })
      }
      .layoutWeight(1)
      .scrollBar(BarState.Off)
      .align(Alignment.TopStart)
      this.Footer()
    }
    .width('100%')
    .height('100%')
    .backgroundColor(COLOR_BG)
  }
}
