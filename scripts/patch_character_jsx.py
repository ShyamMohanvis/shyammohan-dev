with open('src/scene/Character.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update AVATAR_FILES and AVATAR_URL
target_avatar = """const avatarParam = typeof window !== 'undefined' ? new URLSearchParams(window.location.search).get('avatar') : null;
const AVATAR_FILES = { next: 'shyam_character_next', v2: 'shyam_character_v2', final: 'shyam_final_candidate' };
export const AVATAR_URL = `${import.meta.env.BASE_URL}models/${AVATAR_FILES[avatarParam] || 'shyam_meshy_candidate'}.glb`;"""

replacement_avatar = """const avatarParam = typeof window !== 'undefined' ? new URLSearchParams(window.location.search).get('avatar') : null;
const AVATAR_FILES = {
  next: 'shyam_character_next',
  v2: 'shyam_character_v2',
  final: 'shyam_final_candidate',
  meshy: 'shyam_meshy_candidate',
  grab3d: 'grab3d_businessman_rigged',
};
export const AVATAR_URL = `${import.meta.env.BASE_URL}models/${AVATAR_FILES[avatarParam] || 'grab3d_businessman_rigged'}.glb`;"""

assert target_avatar in content, "target_avatar not found!"
content = content.replace(target_avatar, replacement_avatar)

# 2. Update findBone to accept alias arrays
target_find_bone = """export const findBone = (root, name) => {
  let found = null;
  root.traverse((o) => {
    if (!found && o.isBone && o.name.replace(/[.:_]/g, '') === name) found = o;
  });
  return found;
};"""

replacement_find_bone = """export const findBone = (root, names) => {
  const list = Array.isArray(names) ? names : [names];
  const targets = new Set(list.map((n) => n.replace(/[.:_]/g, '').toLowerCase()));
  let found = null;
  root.traverse((o) => {
    if (!found && o.isBone && targets.has(o.name.replace(/[.:_]/g, '').toLowerCase())) found = o;
  });
  return found;
};"""

assert target_find_bone in content, "target_find_bone not found!"
content = content.replace(target_find_bone, replacement_find_bone)

# 3. Update rig bone references
target_bones = """      upperR: findBone(scene, 'UpperArmR'), lowerR: findBone(scene, 'LowerArmR'), wristR: findBone(scene, 'WristR'),
      upperL: findBone(scene, 'UpperArmL'), lowerL: findBone(scene, 'LowerArmL'), wristL: findBone(scene, 'WristL'),
      head: findBone(scene, 'Head'), neck: findBone(scene, 'Neck'),"""

replacement_bones = """      upperR: findBone(scene, ['UpperArmR', 'RightArm', 'ArmR']), lowerR: findBone(scene, ['LowerArmR', 'RightForeArm', 'ForeArmR']), wristR: findBone(scene, ['WristR', 'RightHand', 'HandR']),
      upperL: findBone(scene, ['UpperArmL', 'LeftArm', 'ArmL']), lowerL: findBone(scene, ['LowerArmL', 'LeftForeArm', 'ForeArmL']), wristL: findBone(scene, ['WristL', 'LeftHand', 'HandL']),
      head: findBone(scene, ['Head', 'head']), neck: findBone(scene, ['Neck', 'neck']),"""

assert target_bones in content, "target_bones not found!"
content = content.replace(target_bones, replacement_bones)

# 4. Update target weights and animation time scaling
target_anim = """    const still = 1 - moving;

    const target = {
      Idle: still * (1 - Math.max(wave, present)) * (1 - celebrate * 0.5),
      Idle_Neutral: 0,
      Walk: moving * (1 - run),
      Run: moving * run,
      Wave: still * Math.max(wave, celebrate * 0.7),
      Interact: still * present * (1 - wave),
    };
    for (const name of Object.keys(actions)) {
      weights[name] = damp(weights[name], target[name] ?? 0, 9, dt);
      actions[name].setEffectiveWeight(weights[name]);
    }
    if (actions.Walk) actions.Walk.setEffectiveTimeScale(clamp(v / 1.7, 0.7, 1.4));
    if (actions.Run) actions.Run.setEffectiveTimeScale(clamp(v / 4.4, 0.8, 1.6));"""

replacement_anim = """    const still = 1 - moving;
    const isPenthouse = story.chapter === 'Penthouse' || story.progress > 0.96;
    const penthouseWeight = isPenthouse && still > 0.5 ? 1 : 0;

    const target = {
      Idle: still * (1 - Math.max(wave, present)) * (1 - celebrate * 0.5) * (1 - penthouseWeight),
      Penthouse: still * penthouseWeight,
      Idle_Neutral: 0,
      Walk: moving * (1 - run),
      walk: moving * (1 - run),
      Run: moving * run,
      run: moving * run,
      Wave: still * Math.max(wave, celebrate * 0.7),
      Interact: still * present * (1 - wave),
    };
    for (const name of Object.keys(actions)) {
      weights[name] = damp(weights[name], target[name] ?? 0, 9, dt);
      actions[name].setEffectiveWeight(weights[name]);
    }
    if (actions.Walk) actions.Walk.setEffectiveTimeScale(clamp(v / 1.7, 0.7, 1.4));
    if (actions.walk) actions.walk.setEffectiveTimeScale(clamp(v / 1.7, 0.7, 1.4));
    if (actions.Run) actions.Run.setEffectiveTimeScale(clamp(v / 4.4, 0.8, 1.6));
    if (actions.run) actions.run.setEffectiveTimeScale(clamp(v / 4.4, 0.8, 1.6));
    if (actions.Penthouse) actions.Penthouse.setEffectiveTimeScale(0.85);"""

assert target_anim in content, "target_anim not found!"
content = content.replace(target_anim, replacement_anim)

with open('src/scene/Character.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully patched Character.jsx!")

