import 'package:flutter/material.dart';

import '../../../core/design_system/design_tokens.dart';
import '../application/learning_studio_controller.dart';
import '../domain/foundation_draft.dart';
import '../domain/learning_studio_models.dart';
import 'byte_guide.dart';
import 'case_plans.dart';
import 'chapter_challenge.dart';
import 'foundation_lab.dart';

/// Only the catalog check and lesson completion use the progress gateway.
/// Once recorded, the first response is never overwritten by guided practice.
class CaseLessonPlayer extends StatefulWidget {
  const CaseLessonPlayer({
    required this.lesson,
    required this.controller,
    required this.onNavigate,
    super.key,
  });

  final LearningLesson lesson;
  final LearningStudioController controller;
  final ValueChanged<String> onNavigate;

  @override
  State<CaseLessonPlayer> createState() => _CaseLessonPlayerState();
}

class _CaseLessonPlayerState extends State<CaseLessonPlayer> {
  final _scroll = ScrollController();
  final _focus = FocusNode(skipTraversal: true);
  final _feedback = GlobalKey();
  int _index = 0;
  bool _review = false;
  bool _done = false;
  bool _saving = false;
  String? _receipt;
  CaseChoice? _choice;
  FoundationDraft _draft = FoundationDraft();

  CaseChoice get _labSuccess => (id: 'done', label: '', feedback: _step.success!);

  CasePlan get _plan => casePlans[widget.lesson.lessonId]!;
  LearningComponent get _check => widget.lesson.components.singleWhere(
    (c) => c.kind == LearningComponentKind.knowledgeCheck,
  );
  bool get _atCheck => _index == _plan.practice.length;
  bool get _atReview => _index > _plan.practice.length;
  CaseStep get _step {
    if (_atReview) return _plan.review;
    if (_atCheck) return _plan.check(_check);
    return _plan.practice[_index];
  }
  bool get _solved => _choice?.id == _step.correct;
  bool get _last => _atReview || (_atCheck && !_review);
  bool get _completed =>
      widget.controller.completedLessonIds.contains(widget.lesson.lessonId);

  @override
  void initState() {
    super.initState();
    final saved = widget.controller.casePositions[widget.lesson.lessonId];
    if (!_completed && saved != null) {
      _index = saved.step;
      _review = saved.review;
      _draft = widget.controller.practiceDrafts[widget.lesson.lessonId] ?? FoundationDraft();
      if (_draft.response != null) {
        _choice = _step.lab != null ? _labSuccess :
            _step.choices.where((answer) => answer.id == _draft.response).firstOrNull;
      }
    }
    _rememberStep();
  }

  void _rememberStep() {
    if (_completed) return;
    final positions = widget.controller.casePositions;
    final id = widget.lesson.lessonId;
    widget.controller.practiceDrafts[id] = _draft;
    positions.remove(id);
    positions[id] = (step: _index, review: _review);
  }

  @override
  void dispose() {
    _scroll.dispose();
    _focus.dispose();
    super.dispose();
  }

  void _startPage() {
    if (_scroll.hasClients) _scroll.jumpTo(0);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) _focus.requestFocus();
    });
  }

  Future<void> _pick(CaseChoice answer) async {
    if (_saving || _solved || _done) return;
    final controller = widget.controller;
    final original = controller.answers[_check.componentId];
    final record = _atCheck && !_completed && original == null;
    final missedEarlier =
        !_completed && original != null && original != _step.correct;
    setState(() {
      _choice = answer;
      _draft.response = answer.id;
      if (_atCheck && (answer.id != _step.correct || missedEarlier)) {
        _review = true;
      }
      _saving = record;
    });
    _rememberStep();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      final target = _feedback.currentContext;
      if (target != null) {
        Scrollable.ensureVisible(
          target,
          alignmentPolicy: ScrollPositionAlignmentPolicy.keepVisibleAtEnd,
          duration: AppMotion.duration(context, AppMotion.fast),
        );
      }
    });
    if (record) {
      await controller.answer(widget.lesson, _check, answer.id);
      if (mounted) setState(() => _saving = false);
    }
  }

  Future<void> _advance() async {
    if (_saving || !_solved || _done) return;
    if (!_last) {
      setState(() {
        _index++;
        _draft = FoundationDraft();
        _choice = null;
      });
      _rememberStep();
      _startPage();
      return;
    }
    final controller = widget.controller;
    final replay = _completed;
    if (!replay) {
      setState(() => _saving = true);
      await controller.complete(widget.lesson);
      if (!mounted) return;
    }
    setState(() {
      _saving = false;
      _done = true;
      _receipt = replay ? 'Practice complete' : controller.progressMessage;
    });
    _startPage();
  }

  void _replay() {
    setState(() {
      _index = 0;
      _draft = FoundationDraft();
      _review = false;
      _done = false;
      _choice = null;
      _receipt = null;
    });
    _startPage();
  }

  void _exit() => widget.onNavigate('/learn');

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder:(context,box) {
    final scale = MediaQuery.textScalerOf(context).scale(16)/16;
    final wide = box.maxWidth >= 900 * scale;
    final tiny = box.maxWidth < 480 * scale;
    final total = _plan.practice.length+1;
    final position = _done || _atReview ? total : _index+1;
    final content = _done ? _finish() : wide
        ? Row(crossAxisAlignment:CrossAxisAlignment.start,children:[
            Expanded(flex:41,child:_coach(wide:true)),
            const SizedBox(width:44),
            Expanded(flex:59,child:_exercise()),
          ])
        : Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
            _coach(wide:false), const SizedBox(height:20), _exercise(),
          ]);
    return DecoratedBox(
      decoration:const BoxDecoration(
        gradient:RadialGradient(center:Alignment(-.53,-.46),radius:.78,
            colors:[Color(0xff10284f),lessonInk]),
      ),
      child:SafeArea(
        child:Align(alignment:Alignment.topCenter,child:ConstrainedBox(
          constraints:BoxConstraints(maxWidth:wide ? 1070 : 690),
          child:Column(children:[
            Padding(padding:EdgeInsets.fromLTRB(tiny ? 12 : 24,12,tiny ? 12 : 24,10),
              child:Column(children:[
                Row(children:[
                  IconButton(tooltip:'Back to Learning Studio',onPressed:_exit,
                    style:IconButton.styleFrom(backgroundColor:lessonPanel),
                    icon:const Icon(Icons.close_rounded,color:lessonSoft)),
                  const SizedBox(width:12),
                  Expanded(child:Text(_plan.name,maxLines:2,overflow:TextOverflow.ellipsis,
                    style:lessonTitle.copyWith(fontSize:tiny ? 16 : 21))),
                  const SizedBox(width:8),
                  Text(_done ? 'Done' : _atReview ? 'Review' : '$position / $total',
                    style:lessonBody.copyWith(color:lessonBlue,fontWeight:FontWeight.w700)),
                ]),
                const SizedBox(height:12),
                Semantics(label:'Lesson progress',value:'$position of $total',
                  child:Row(children:[
                    for(int i=0;i<total;i++) ...[
                      if(i!=0) const SizedBox(width:7),
                      Expanded(child:AnimatedContainer(
                        duration:AppMotion.duration(context,AppMotion.fast),height:8,
                        decoration:BoxDecoration(
                          color:_done || i<_index || i==_index && _solved
                            ? lessonMint : i==_index ? lessonBlue : const Color(0xff2b3a54),
                          borderRadius:BorderRadius.circular(6)),
                      )),
                    ],
                  ]),
                ),
              ]),
            ),
            Expanded(child:SingleChildScrollView(
              key:const Key('case-lesson'),controller:_scroll,
              padding:EdgeInsets.fromLTRB(tiny ? 16 : 24,wide ? (box.maxHeight*.10).clamp(28.0,96.0) : 13,
                tiny ? 16 : 24,44),
              child:content,
            )),
          ]),
        )),
      ),
    );
  });

  Widget _heading(String title,{bool centered=false}) => Focus(
    focusNode:_focus,
    child:Semantics(header:true,child:Text(title,
      textAlign:centered ? TextAlign.center : TextAlign.start,
      style:TextStyle(color:Colors.white,fontSize:MediaQuery.sizeOf(context).width<540 ? 24 : 31,
        height:1.16,letterSpacing:-.75,fontWeight:FontWeight.w800))),
  );

  Widget _coach({required bool wide}) {
    final pose = _solved ? GuidePose.celebrate :
        _choice != null || _draft.hint != null ? GuidePose.hint :
        _step.teach != null ? GuidePose.read : GuidePose.wave;
    final hero = ByteGuide(pose,size:wide ? 174 : 88);
    final title = _heading(_step.question);
    final small = MediaQuery.textScalerOf(context).scale(16)>22 || MediaQuery.sizeOf(context).width<360;
    return Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
      if(wide || small) ...[
        hero,const SizedBox(height:16),title,
      ] else Row(children:[hero,const SizedBox(width:14),Expanded(child:title)]),
      if(_step.teach case final line?) ...[
        const SizedBox(height:13),Text(line,style:lessonBody.copyWith(color:lessonSoft,fontSize:wide ? 19 : 17)),
      ],
      const SizedBox(height:10),
      TextButton.icon(
        key:const Key('guide-open'),
        onPressed:()=>openGuide(context,widget.lesson.lessonId),
        icon:const Icon(Icons.auto_stories_rounded,size:21,color:lessonBlue),
        label:const Wrap(children:[
          Text('Learn with ',style:TextStyle(fontSize:16,color:lessonBlue)),
          Text('Byte',style:TextStyle(fontSize:16,color:lessonBlue,fontWeight:FontWeight.w700)),
        ]),
      ),
    ]);
  }

  Widget _exercise() => Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
    if(_step.lab case final lab?)
      FoundationLab(lab:lab,draft:_draft,done:_solved,
        changed:()=>setState((){}), solve:()=>_pick(_labSuccess))
    else if(_step.findClue)
      _inbox()
    else
      _decision(),
    if(_choice case final choice?)
      Padding(key:_feedback,padding:const EdgeInsets.only(top:16),
        child:Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
          Semantics(liveRegion:true,child:Row(crossAxisAlignment:CrossAxisAlignment.start,children:[
            Icon(_solved ? Icons.check_circle_rounded : Icons.lightbulb_rounded,
                color:_solved ? lessonMint : lessonGold,size:24),
            const SizedBox(width:11),
            Expanded(child:Text(choice.feedback,
              style:lessonBody.copyWith(color:_solved ? lessonMint : lessonGold))),
          ])),
          if(_solved) ...[
            const SizedBox(height:15),
            _action(key:const Key('case-next'),label:_saving ? 'Saving…' : _last
                ? 'Finish case' : _atCheck ? 'Try a fresh example' : 'Continue',
              onPressed:_saving ? null : _advance),
          ],
        ])),
  ]);

  Widget _inbox() {
    final game = widget.lesson.lessonId=='phishing_basics';
    return LessonPanel([
      Row(children:[
        CircleAvatar(backgroundColor:game ? lessonGold : lessonBlue, radius:23,
          child:Icon(game ? Icons.sports_esports_rounded : Icons.school_rounded,color:lessonInk)),
        const SizedBox(width:13),
        Expanded(child:Text(_step.sender,style:lessonTitle)),
        const SizedBox(width:8),
        const Icon(Icons.mark_email_unread_outlined,color:lessonSoft,size:23),
      ]),
      const Padding(padding:EdgeInsets.symmetric(vertical:15),child:Divider(color:Color(0xff3a4e6b),height:1)),
      Container(
        padding:const EdgeInsets.all(9),
        decoration:BoxDecoration(color:const Color(0xffecf4ff),borderRadius:BorderRadius.circular(18)),
        child:Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
          for(final choice in _step.choices) Builder(builder:(context){
            final chosen = choice.id==_choice?.id;
            return Semantics(selected:chosen,button:true,child:Material(
              color:chosen ? _solved ? const Color(0xff98eccb) : const Color(0xffffdf9a) : Colors.transparent,
              borderRadius:BorderRadius.circular(10),
              child:InkWell(key:Key('case-choice-${choice.id}'),
                borderRadius:BorderRadius.circular(10),
                hoverColor:const Color(0xffd6e7ff),focusColor:const Color(0xffc4dcff),
                onTap:_solved ? null : ()=>_pick(choice),
                child:Padding(padding:const EdgeInsets.symmetric(vertical:14,horizontal:11),
                  child:Row(children:[
                    Expanded(child:Text(choice.label,style:const TextStyle(
                      color:Color(0xff102747),fontSize:19,fontWeight:FontWeight.w500,
                      height:1.42,decoration:TextDecoration.underline,
                      decorationColor:Color(0xff7694bd),decorationStyle:TextDecorationStyle.dashed))),
                    const SizedBox(width:8),
                    Icon(chosen ? _solved ? Icons.check_circle_rounded : Icons.info_outline_rounded : Icons.touch_app_outlined,
                      color:const Color(0xff395c8c),size:20),
                  ])),
              ),
            ));
          }),
        ]),
      ),
    ]);
  }

  Widget _decision() {
    final maya = _step.sender == 'Maya';
    final pressure = _step.sender == 'School support' && _index==1;
    final title = _atCheck ? 'Final check' : _step.sender;
    return LessonPanel([
      lessonLabel(title, _atCheck ? Icons.verified_outlined :
          _step.compare ? Icons.compare_rounded : Icons.forum_rounded),
      const SizedBox(height:16),
      if (pressure && _draft.showOriginal) ...[
        Text('Original message',style:lessonBody.copyWith(color:lessonGold,fontWeight:FontWeight.bold)),
        const SizedBox(height:6),
        const Text('Your school account closes in 10 minutes. Reply with your password to keep it open.',
          style:lessonBody),
        const Padding(padding:EdgeInsets.symmetric(vertical:12),child:Divider(height:1)),
        Text('Without the deadline',style:lessonBody.copyWith(color:lessonBlue)),
      ],
      Text(_step.message!,style:lessonBody.copyWith(fontSize:19)),
      if(pressure)
        Align(alignment:Alignment.centerLeft,child:TextButton(
          key:const Key('compare-deadline'),
          onPressed:()=>setState(()=>_draft.showOriginal=!_draft.showOriginal),
          child:Text(_draft.showOriginal ? 'Hide original' : 'Compare with original',style:const TextStyle(fontSize:16)),
        )),
      const SizedBox(height:16),
      for(final choice in _step.choices) ...[
        if(choice != _step.choices.first) const SizedBox(height:10),
        _choiceButton(choice,maya),
      ],
      if(maya && _choice!=null) ...[
        const SizedBox(height:14),
        Semantics(liveRegion:true,child:Container(
          decoration:BoxDecoration(color:const Color(0xff263e60),borderRadius:BorderRadius.circular(16)),
          padding:const EdgeInsets.all(15),
          child:Text(switch(_choice!.id) {
            'a'=>'Maya got a reply. “It’s official! Sign in here to get the coins.”',
            'b'=>'Maya checked the game. Her Rewards screen shows no new prizes.',
            _=>'A page with the same logo asks Maya to enter her password again.',
          },style:lessonBody),
        )),
      ],
    ]);
  }

  Widget _choiceButton(CaseChoice choice,bool maya) {
    final selected = choice.id==_choice?.id;
    final icon = selected ? _solved ? Icons.check_circle_rounded : Icons.refresh_rounded
      : maya ? switch(choice.id){
          'a'=>Icons.chat_outlined,'b'=>Icons.sports_esports_rounded,_=>Icons.link_rounded,
        }
      : _step.compare ? Icons.mark_email_read_outlined : Icons.radio_button_unchecked_rounded;
    return LessonButton(choice.label,icon, _solved || _saving ? null : ()=>_pick(choice),
      key:Key('case-choice-${choice.id}'),picked:selected,
      tint:selected ? _solved ? lessonMint : lessonGold : lessonBlue);
  }

  Widget _action({required Key key,required String label,required VoidCallback? onPressed}) =>
      FilledButton(
        key:key,onPressed:onPressed,
        style:FilledButton.styleFrom(backgroundColor:lessonBlue,foregroundColor:lessonInk,
          minimumSize:const Size(48,54),padding:const EdgeInsets.all(15),
          shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(16)),
          textStyle:const TextStyle(fontSize:18,fontWeight:FontWeight.w700)),
        child:Text(label,textAlign:TextAlign.center),
      );

  Future<void> _checkpoint() async {
    final controller = widget.controller;
    await showDialog<bool>(context:context,builder:(_)=>ChapterChallenge(
      path:LearningPathId.foundations,color:lessonBlue,
      onSolved:()=>controller.solveCheckpoint(LearningPathId.foundations),
      canAdvance:false,
    ));
    if(mounted && controller.checkpoints.contains(LearningPathId.foundations)) _exit();
  }

  Widget _finish() {
    final controller = widget.controller;
    final next = controller.recommendation();
    final title = next==null ? null : casePlans[next.lessonId]?.name ?? next.title;
    final challenge = (next==null || next.pathId!=LearningPathId.foundations)
      && !controller.checkpoints.contains(LearningPathId.foundations);
    return Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:550),
      child:Column(crossAxisAlignment:CrossAxisAlignment.stretch,children:[
        const Center(child:ByteGuide(GuidePose.celebrate,size:176)),
        const SizedBox(height:14),_heading(_plan.skill,centered:true),
        const SizedBox(height:13),
        Text(_plan.takeaway,textAlign:TextAlign.center,style:lessonBody.copyWith(fontSize:19,color:lessonSoft)),
        if(_receipt case final receipt?) ...[
          const SizedBox(height:14),
          Semantics(liveRegion:true,child:Text(receipt,textAlign:TextAlign.center,
              style:lessonBody.copyWith(color:lessonMint,fontSize:16))),
        ],
        const SizedBox(height:21),
        _action(key:const Key('case-forward'),
          label:challenge ? 'Try the chapter challenge' : title==null ? 'Back to the Studio' : 'Next · $title',
          onPressed:challenge ? _checkpoint : () => widget.onNavigate(
            next==null ? '/learn' : '/learn/lesson/${next.lessonId}')),
        const SizedBox(height:10),
        Wrap(alignment:WrapAlignment.center,spacing:14,children:[
          TextButton(key:const Key('case-replay'),onPressed:_replay,
            child:const Text('Replay this case',style:TextStyle(fontSize:17))),
          TextButton(onPressed:_exit,child:const Text('Back to Studio',style:TextStyle(fontSize:17))),
        ]),
      ]),
    ));
  }
}
