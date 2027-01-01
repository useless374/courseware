# -*- coding: utf-8 -*-
"""生成智驾小车 10-13 课 Mind+ .mp 程序（基于本地已验证 .mp 的积木口径组合）。
思路：克隆一个含所需扩展包的骨架 .mp，仅替换 page1 的 blocks，保留 page0/page2/资源/扩展。
只使用在本地 .mp 中出现过的 opcode 形态，最大限度保证 Mind+ 能加载。
"""
import zipfile, json, os, shutil

ROOT = r'D:/mytemp/工作/兼职/智驾小车'
SK_PATROL = ROOT + r'/level9_巡线/巡线.mp'
SK_ULTRA  = ROOT + r'/level5_超声波警戒/超声波_警戒.mp'
SK_IR     = ROOT + r'/level6_红外遥控/红外遥控.mp'
SK_COLL   = ROOT + r'/level7_碰撞测试/碰撞测试.mp'
OUT = r'D:/mytemp/cw_site/_mp_out'

VALON = 'yfrobot-yfrobot_valon_mpython_3-thirdex.'


class B:
    def __init__(self, stage_vars):
        self.blocks = {}
        self.i = 0
        self.stage_vars = stage_vars
        self.name2id = {v[0]: k for k, v in stage_vars.items()}

    def nid(self):
        self.i += 1
        return 'b%d' % self.i

    def var(self, name):
        if name not in self.name2id:
            vid = self.nid()
            self.stage_vars[vid] = [name, 0]
            self.name2id[name] = vid
        return self.name2id[name]

    # ---- input encodings (mirror Scratch3 / Mind+ from skeletons) ----
    def num(self, v):   return [1, [4, str(v)]]
    def whole(self, v): return [1, [6, str(v)]]
    def pos(self, v):   return [1, [5, str(v)]]
    def angle(self, v): return [1, [8, str(v)]]
    def txt(self, s):   return [1, [10, str(s)]]
    def varin(self, name): return [3, [12, name, self.var(name)], [10, '']]

    def menu(self, opcode, field, value):
        bid = self.nid()
        self.blocks[bid] = {'opcode': opcode, 'next': None, 'parent': None,
                            'inputs': {}, 'fields': {field: [str(value), None]},
                            'shadow': True, 'topLevel': False}
        return [1, bid]

    def mrange(self, v):
        bid = self.nid()
        self.blocks[bid] = {'opcode': 'math_range', 'next': None, 'parent': None,
                            'inputs': {}, 'fields': {'NUM': [str(v), None]},
                            'shadow': True, 'topLevel': False}
        return [1, bid]

    def color(self, hexv):
        bid = self.nid()
        self.blocks[bid] = {'opcode': 'colour_palette', 'next': None, 'parent': None,
                            'inputs': {}, 'fields': {'COLOUR': [hexv, None]},
                            'shadow': True, 'topLevel': False}
        return [1, bid]

    def rep(self, opcode, inputs=None, fields=None):
        bid = self.nid()
        self.blocks[bid] = {'opcode': opcode, 'next': None, 'parent': None,
                            'inputs': inputs or {}, 'fields': fields or {},
                            'shadow': False, 'topLevel': False}
        return bid

    def cmd(self, opcode, inputs=None, fields=None):
        return self.rep(opcode, inputs, fields)

    # ---- expressions ----
    def ir_val(self):
        return self.rep(VALON + 'IRReceiveValue')
    def acc(self, axis='X'):
        return self.rep('esp32.esp32_acceleration', fields={'TYPE': [axis, None]})
    def ultra(self):
        return self.rep('sen0001.readUltrasound',
                        fields={'UNIT': ['cm', None], 'TRIG': ['P8', None], 'ECHO': ['P7', None]})
    def eq(self, a_input, b_input):
        return self.rep('operator_equals', inputs={'OPERAND1': a_input, 'OPERAND2': b_input})
    def gt(self, a_input, b_input):
        return self.rep('operator_gt', inputs={'OPERAND1': a_input, 'OPERAND2': b_input})
    def lt(self, a_input, b_input):
        return self.rep('operator_lt', inputs={'OPERAND1': a_input, 'OPERAND2': b_input})
    def not_(self, boolid):
        return self.rep('operator_not', inputs={'OPERAND': [2, boolid]})
    def sub(self, a_input, b_input):
        return self.rep('operator_subtract', inputs={'OPERAND1': a_input, 'OPERAND2': b_input})
    def abs_(self, num_input):
        return self.rep('operator_mathop', inputs={'NUM': num_input}, fields={'OPERATOR': ['abs', None]})

    # ---- statements (return block id) ----
    def wait(self, sec):
        return self.cmd('control_wait', {'DURATION': self.pos(sec)})
    def setvar(self, name, val_input):
        return self.cmd('data_setvariableto', {'VALUE': val_input},
                        {'VARIABLE': [name, self.var(name)]})
    def car(self, speed, dir_):
        return self.cmd(VALON + 'carDrive', {'SPEED': self.mrange(speed)}, {'DIR': [str(dir_), None]})
    def carvar(self, varname, dir_):
        return self.cmd(VALON + 'carDrive', {'SPEED': self.varin(varname)}, {'DIR': [str(dir_), None]})
    def carstop(self):
        return self.cmd(VALON + 'carStop')
    def motor(self, motor_id, speed, dir_):
        return self.cmd(VALON + 'motorDrive', {'SPEED': self.mrange(speed)},
                        {'MOT': [str(motor_id), None], 'DIR': [str(dir_), None]})
    def motorstop(self, motor_id):
        return self.cmd(VALON + 'motorStop', fields={'MOT': [str(motor_id), None]})
    def servo(self, deg):
        if isinstance(deg, int):
            return self.cmd('steer.setservo', {'DEGREE': self.angle(deg)}, {'PIN': ['P9', None]})
        return self.cmd('steer.setservo', {'DEGREE': deg}, {'PIN': ['P9', None]})
    def light(self, hexv):
        return self.cmd('esp32.esp32_setLightsColor',
                        {'LIGHTS': self.menu('esp32.menu.lightsMenu', 'lightsMenu', 0),
                         'COLOR': self.color(hexv)})
    def rgb_off(self):
        return self.cmd('esp32.esp32_rgbDisable', fields={'INDEX': ['all', None]})
    def disp_line(self, text_input, line=1):
        return self.cmd('esp32.esp32_displayInLine',
                        {'TEXT': text_input,
                         'LINE': self.menu('esp32.menu.oledLineMenu', 'oledLineMenu', line)})
    def get_ir(self):
        return self.cmd(VALON + 'getIRReceive')

    # ---- control ----
    def forever(self, child_first):
        bid = self.nid()
        sub = {}
        if child_first:
            sub['SUBSTACK'] = [2, child_first]; self.blocks[child_first]['parent'] = bid
        self.blocks[bid] = {'opcode': 'control_loop', 'next': None, 'parent': None,
                            'inputs': sub, 'fields': {}, 'shadow': False, 'topLevel': False}
        return bid

    def if_then(self, cond_id, child_first):
        bid = self.nid()
        ins = {'CONDITION': [2, cond_id]}
        if child_first:
            ins['SUBSTACK'] = [2, child_first]; self.blocks[child_first]['parent'] = bid
        self.blocks[cond_id]['parent'] = bid
        self.blocks[bid] = {'opcode': 'control_if', 'next': None, 'parent': None,
                            'inputs': ins, 'fields': {}, 'shadow': False, 'topLevel': False}
        return bid

    def if_else(self, cond_id, then_first, else_first):
        bid = self.nid()
        ins = {'CONDITION': [2, cond_id]}
        if then_first:
            ins['SUBSTACK'] = [2, then_first]; self.blocks[then_first]['parent'] = bid
        if else_first:
            ins['SUBSTACK2'] = [2, else_first]; self.blocks[else_first]['parent'] = bid
        self.blocks[cond_id]['parent'] = bid
        self.blocks[bid] = {'opcode': 'control_if_else', 'next': None, 'parent': None,
                            'inputs': ins, 'fields': {}, 'shadow': False, 'topLevel': False}
        return bid

    def repeat(self, times, child_first):
        bid = self.nid()
        ins = {'TIMES': times}
        if child_first:
            ins['SUBSTACK'] = [2, child_first]; self.blocks[child_first]['parent'] = bid
        self.blocks[bid] = {'opcode': 'control_repeat', 'next': None, 'parent': None,
                            'inputs': ins, 'fields': {}, 'shadow': False, 'topLevel': False}
        return bid

    def seq(self, items):
        first = None; prev = None
        for bid in items:
            if bid is None:
                continue
            if prev is not None:
                self.blocks[prev]['next'] = bid
                self.blocks[bid]['parent'] = prev
            else:
                first = bid
            prev = bid
        return first

    def finish(self, stmt_bids):
        first = self.seq(stmt_bids)
        hat = self.nid()
        self.blocks[hat] = {'opcode': 'esp32.esp32_functions', 'next': first, 'parent': None,
                            'position': {'x': 80, 'y': 60}, 'inputs': {}, 'fields': {},
                            'shadow': False, 'topLevel': True, 'x': 80, 'y': 60}
        if first:
            self.blocks[first]['parent'] = hat


def clone_with(blocks, stage_vars, skeleton, outpath):
    z = zipfile.ZipFile(skeleton)
    pj = json.loads(z.read('project.json').decode('utf-8'))
    # replace stage vars
    pj['page1']['targets'][0]['variables'] = stage_vars
    # 补 parent：任何被输入引用的子块若 parent 为空，指向引用者（更贴近 Mind+ 原始结构）
    for bid, b in blocks.items():
        if not isinstance(b, dict):
            continue
        for v in (b.get('inputs') or {}).values():
            if isinstance(v, list) and len(v) >= 2 and isinstance(v[1], str) and v[1] in blocks:
                child = v[1]
                if blocks[child].get('parent') is None:
                    blocks[child]['parent'] = bid
    # replace sprite blocks
    pj['page1']['targets'][1]['blocks'] = blocks
    pj['pageIndex'] = 1
    newjson = json.dumps(pj, ensure_ascii=False)
    tmp = outpath + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for item in z.infolist():
            if item.filename == 'project.json':
                zo.writestr('project.json', newjson)
            else:
                zo.writestr(item, z.read(item.filename))
    z.close()
    os.replace(tmp, outpath)


def new_builder(skeleton):
    z = zipfile.ZipFile(skeleton)
    pj = json.loads(z.read('project.json').decode('utf-8'))
    z.close()
    return B(pj['page1']['targets'][0]['variables']), pj['page1']['targets'][0]['variables']


# ============ 第10课 单轮急弯+速度优化（motorDrive） ============
def build_L10():
    b, sv = new_builder(SK_PATROL)
    enable = b.cmd(VALON + 'patrolSensorEnable', fields={'ENABLE': ['HIGH', None]})

    def circle(x, psn, y=10):
        cond = b.rep(VALON + 'readPatrolSensor', fields={'PSN': [psn, None]})
        on = b.cmd('esp32.esp32_circleDrawing',
                   {'X': b.mrange(x), 'Y': b.mrange(y), 'RADIUS': b.num(5)}, {'FILL': ['FILL', None]})
        off = b.cmd('esp32.esp32_circleDrawing',
                    {'X': b.mrange(x), 'Y': b.mrange(y), 'RADIUS': b.num(5)}, {'FILL': ['NOTFILL', None]})
        return b.if_else(cond, on, off)

    fill = b.cmd('esp32.esp32_fillScreen', fields={'COLOR': ['Black', None]})
    c1 = circle(28, 'P0'); c2 = circle(64, 'P2'); c3 = circle(100, 'P3')
    w = b.wait(0.03)
    # 中间压线 S0 -> 前进（直行速度 150）
    s0 = b.rep(VALON + 'readPatrolSensors', fields={'PSNS': ['S0', None]})
    if_mid = b.if_then(s0, b.carvar('speed_run', 0))
    # 左边压线 S1(●○○) -> 需要左转：右轮走、左轮停（单轮转向，转弯速度 120）
    s1 = b.rep(VALON + 'readPatrolSensors', fields={'PSNS': ['S1', None]})
    lt = b.seq([b.motor(0, 120, 0), b.motorstop(1)])   # MOTORN: RIGHT=0,LEFT=1
    if_left = b.if_then(s1, lt)
    # 右边压线 S2(○○●) -> 需要右转：左轮走、右轮停
    s2 = b.rep(VALON + 'readPatrolSensors', fields={'PSNS': ['S2', None]})
    rt = b.seq([b.motor(1, 120, 0), b.motorstop(0)])
    if_right = b.if_then(s2, rt)
    body = b.seq([fill, c1, c2, c3, w, if_mid, if_left, if_right])
    loop = b.forever(body)
    b.finish([enable, b.setvar('speed_run', b.num(150)), loop])
    clone_with(b.blocks, sv, SK_PATROL, os.path.join(OUT, '第10课-巡线-单轮急弯.mp'))


# ============ 第11课 智能避障（超声波+舵机左右看+转向） ============
def build_L11():
    b, sv = new_builder(SK_ULTRA)
    center = b.servo(90)  # 舵机头回正
    # 主循环：测距显示 + 判断
    setd = b.setvar('dist', [3, b.ultra(), [10, '']])
    show = b.disp_line([3, b.ultra(), [10, '']], 1)
    # 近（<=10cm）：停车 -> 左看 -> 右看 -> 回正 -> 往远的一边转（扁平拼接，避免子链被覆盖）
    cmpLR = b.gt(b.varin('dL'), b.varin('dR'))
    turnL = b.seq([b.car(100, 3), b.wait(0.5), b.carstop()])
    turnR = b.seq([b.car(100, 2), b.wait(0.5), b.carstop()])
    choose = b.if_else(cmpLR, turnL, turnR)
    near_body = b.seq([
        b.carstop(),
        b.servo(30), b.wait(0.4), b.setvar('dL', [3, b.ultra(), [10, '']]),
        b.servo(150), b.wait(0.4), b.setvar('dR', [3, b.ultra(), [10, '']]),
        b.servo(90), b.wait(0.2),
        choose,
    ])
    # 远（>10cm）：前进
    cond = b.gt([3, b.ultra(), [10, '']], b.num(10))
    main_if = b.if_else(cond, b.car(100, 0), near_body)
    body = b.seq([setd, show, main_if, b.wait(0.05)])
    loop = b.forever(body)
    b.finish([center, loop])
    clone_with(b.blocks, sv, SK_ULTRA, os.path.join(OUT, '第11课-避障-完整.mp'))


# ============ 第13课 智能车控（红外锁车 + 加速度防盗 + 解锁遥控） ============
def build_L13():
    b, sv = new_builder(SK_IR)
    # 门控：收到新码（IRReceiveValue != "0"）
    gate_cond = b.not_(b.eq([3, b.ir_val(), [10, '']], b.txt('"0"')))
    # 锁车：红键 FFA25D -> lock=1, jsd=当前加速度(记安静基准)
    lock_body = b.seq([
        b.setvar('lock', b.num(1)),
        b.setvar('jsd', [3, b.acc('X'), [10, '']]),
        b.disp_line(b.txt('CAR LOCKED'), 1),
    ])
    a_lock = b.if_then(b.eq([3, b.ir_val(), [10, '']], b.txt('"FFA25D"')), lock_body)
    # 解锁：B 键 FF629D -> lock=0
    unlock_body = b.seq([b.setvar('lock', b.num(0)), b.rgb_off(), b.disp_line(b.txt('UNLOCKED'), 1)])
    a_unlock = b.if_then(b.eq([3, b.ir_val(), [10, '']], b.txt('"FF629D"')), unlock_body)
    # 防盗：lock==1 时 |acc-jsd|>50 -> 闪红灯 + 停车
    diff = b.abs_([3, b.sub([3, b.acc('X'), [10, '']], b.varin('jsd')), [10, '']])
    alarm_cond = b.gt([3, diff, [10, '']], b.num(50))
    flash = b.seq([b.light('#ff0000'), b.wait(0.3), b.rgb_off(), b.wait(0.3)])
    locked_branch = b.seq([b.if_then(alarm_cond, flash), b.carstop()])
    # 解锁遥控：上下左右 + 停
    remote = b.seq([
        b.if_then(b.eq([3, b.ir_val(), [10, '']], b.txt('"FF02FD"')), b.car(80, 0)),   # 上
        b.if_then(b.eq([3, b.ir_val(), [10, '']], b.txt('"FF9867"')), b.car(80, 1)),   # 下
        b.if_then(b.eq([3, b.ir_val(), [10, '']], b.txt('"FFE01F"')), b.car(80, 3)),   # 左
        b.if_then(b.eq([3, b.ir_val(), [10, '']], b.txt('"FF906F"')), b.car(80, 2)),   # 右
        b.if_then(b.eq([3, b.ir_val(), [10, '']], b.txt('"FFA857"')), b.carstop()),    # 停
    ])
    is_locked = b.eq(b.varin('lock'), b.num(1))
    state = b.if_else(is_locked, locked_branch, remote)
    gate_body = b.seq([a_lock, a_unlock, state])
    loop_body = b.seq([b.get_ir(), b.if_then(gate_cond, gate_body)])
    loop = b.forever(loop_body)
    b.finish([b.setvar('lock', b.num(0)), b.setvar('jsd', b.num(0)), b.servo(90), loop])
    clone_with(b.blocks, sv, SK_IR, os.path.join(OUT, '第13课-车控-完整.mp'))


# ============ 第12课 车联网（无无线广播扩展：单板碰撞报警） ============
def build_L12():
    b, sv = new_builder(SK_COLL)
    # |accX| > 700 -> 闪红灯 5 次 + 停车，否则正常前进（单板，无无线广播）
    cond = b.gt([3, b.abs_([3, b.acc('X'), [10, '']]), [10, '']], b.num(700))
    flash_child = b.seq([b.light('#ff0000'), b.wait(0.2), b.rgb_off(), b.wait(0.2)])
    hit = b.seq([b.repeat(b.whole(5), flash_child), b.carstop()])
    go = b.seq([b.rgb_off(), b.car(100, 0)])
    branch = b.if_else(cond, hit, go)
    loop = b.forever(b.seq([branch, b.wait(0.05)]))
    b.finish([b.servo(90), loop])
    clone_with(b.blocks, sv, SK_COLL, os.path.join(OUT, '第12课-车联网-单板碰撞报警.mp'))


# ============ 结构校验 ============
KNOWN_PREFIX = ('esp32.', VALON, 'control_', 'operator_', 'data_', 'math_',
                'colour_', 'sen0001.', 'steer.')

def validate(path):
    z = zipfile.ZipFile(path)
    errs = []
    try:
        pj = json.loads(z.read('project.json').decode('utf-8'))
    except Exception as e:
        return ['project.json 解析失败: %s' % e]
    pg = pj.get('page1', {})
    if not pg.get('targets'):
        return ['page1.targets 缺失']
    stage_vars = pg['targets'][0].get('variables', {})
    sprite = pg['targets'][1]
    blocks = sprite.get('blocks', {})
    vids = set(stage_vars.keys()) | set(sprite.get('variables', {}).keys())
    for bid, b in blocks.items():
        if not isinstance(b, dict):
            if bid not in blocks:  # string-ref to primitive?
                pass
            continue
        op = b.get('opcode', '')
        if not any(op.startswith(p) for p in KNOWN_PREFIX):
            errs.append('未知 opcode: %s (%s)' % (op, bid))
        # next/parent refs
        for key in ('next', 'parent'):
            v = b.get(key)
            if isinstance(v, str) and v not in blocks:
                errs.append('%s 指向不存在的块 %s (%s)' % (key, v, bid))
        # inputs: block refs exist
        for k, v in (b.get('inputs') or {}).items():
            if not isinstance(v, list):
                continue
            # forms: [1|2|3, id] or [1|2|3, id, shadow]
            if len(v) >= 2 and isinstance(v[1], str):
                ref = v[1]
                if ref not in blocks:
                    errs.append('input %s 引用缺失块 %s (%s)' % (k, ref, bid))
        # fields: variable ids exist
        for k, fv in (b.get('fields') or {}).items():
            if isinstance(fv, list) and len(fv) >= 2 and k == 'VARIABLE':
                if fv[1] not in vids:
                    errs.append('变量 %s id=%s 未声明 (%s)' % (fv[0], fv[1], bid))
    # 真悬空块检测：非影子、非顶层、无父、且未被任何输入引用
    refd = set()
    for b in blocks.values():
        if isinstance(b, dict):
            for v in (b.get('inputs') or {}).values():
                if isinstance(v, list) and len(v) >= 2 and isinstance(v[1], str):
                    refd.add(v[1])
    for bid, b in blocks.items():
        if isinstance(b, dict) and not b.get('shadow') and not b.get('topLevel'):
            if b.get('parent') is None and bid not in refd:
                errs.append('悬空块(无父无引用): %s %s' % (b.get('opcode'), bid))
    # topLevel presence
    tops = [b for b in blocks.values() if isinstance(b, dict) and b.get('topLevel')]
    if not tops:
        errs.append('无顶层帽子块(topLevel)')
    return errs


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    # 第10课：直接复用已验证成品（保证可用）
    shutil.copyfile(SK_PATROL, os.path.join(OUT, '第10课-巡线-初级(已验证).mp'))
    tasks = [('L10单轮', build_L10), ('L11', build_L11), ('L13', build_L13), ('L12', build_L12)]
    for name, fn in tasks:
        try:
            fn()
            print('[OK] 生成', name)
        except Exception as e:
            import traceback; traceback.print_exc()
            print('[FAIL]', name, e)
    print('\n===== 校验 =====')
    for f in sorted(os.listdir(OUT)):
        if f.endswith('.mp'):
            errs = validate(os.path.join(OUT, f))
            print(f, '=>', 'PASS' if not errs else ('%d 问题' % len(errs)))
            for e in errs[:8]:
                print('   -', e)
