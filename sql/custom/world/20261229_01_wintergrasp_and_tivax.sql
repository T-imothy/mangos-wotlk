-- Wrath 3.3.5. Victory already grants honor and marks in the first two
-- effects. BattlefieldWG credits the winning faction's quest separately.
-- Only detach the orphan third trigger while its template is missing.
UPDATE spell_template AS victory
LEFT JOIN spell_template AS child ON child.Id = 58931
SET victory.Effect3 = 0, victory.EffectTriggerSpell3 = 0, victory.EffectImplicitTargetA3 = 0
WHERE victory.Id = 56902 AND child.Id IS NULL
  AND victory.Effect1 = 45 AND victory.EffectBasePoints1 = 2999
  AND victory.Effect2 = 24 AND victory.EffectItemType2 = 43589 AND victory.EffectBasePoints2 = 2
  AND victory.Effect3 = 64 AND victory.EffectTriggerSpell3 = 58931
  AND victory.EffectImplicitTargetA3 = 1 AND victory.EffectImplicitTargetB3 = 0
  AND victory.EffectMiscValue3 = 0 AND victory.EffectApplyAuraName3 = 0;

-- Mark Tivax's existing repeatable Scorch as CAST_MAIN_SPELL for ranged mode.
UPDATE creature_ai_scripts
SET action1_param3 = 256
WHERE id = 2677003 AND creature_id = 26770 AND event_type = 9
  AND event_param1 = 0 AND event_param2 = 30
  AND action1_type = 11 AND action1_param1 = 13878 AND action1_param2 = 1 AND action1_param3 = 0
  AND EXISTS (SELECT 1 FROM spell_template WHERE Id = 13878);
