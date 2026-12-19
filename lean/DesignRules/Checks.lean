import DesignRules.All
import DesignRules.Facts
import DesignRules.ValueChecks

/-!
# DesignRules.Checks: what the kernel proves about the library

Written by hand. Each check is a Boolean function. Each theorem states the EXACT list of the
rules that fail a check, and the kernel proves it. One rule too many or too few in a list
fails the build. So a change of the source that breaks the structure cannot pass unseen.
-/

namespace DesignRules

def ids (rs : List Rule) : List RuleId := rs.map (·.id)

def rising : List Nat → Bool
  | a :: b :: rest => a < b && rising (b :: rest)
  | _ => true

/-- The five sections that every rule owes, each exactly once. -/
def coreOk (r : Rule) : Bool :=
  r.count .rule == 1 && r.count .grounding == 1 && r.count .test == 1 &&
  r.count .wrong == 1 && r.count .right == 1

/-- A score ladder is written as rungs that rise from 0 to 10 and hold the threshold rung 5. -/
def ladderOk (r : Rule) : Bool :=
  let l := r.rungs
  !r.has .score || (rising l && l.head? == some 0 && l.getLast? == some 10 && l.contains 5)

/-- The library holds 198 rules. -/
theorem rule_count : allRules.length = 296 := by decide +kernel

/-- Every id of `RuleId` is the id of exactly one rule, in the order of the files. -/
theorem every_id_once : ids allRules = RuleId.all := by decide +kernel

/-- Every rule holds its rule, its grounding, its test, a wrong and a right example, each once. -/
theorem core_sections : ids (allRules.filter (!coreOk ·)) = [] := by decide +kernel

/-- The rules with no crop. -/
theorem without_crop : ids (allRules.filter (!·.has .crop)) =
    [.FEED_8, .PERF_1, .PERF_2, .PERF_3, .PERF_4, .PERF_5] := by decide +kernel

/-- The rules with no score ladder. -/
theorem without_ladder : ids (allRules.filter (!·.has .score)) =
    [.FEED_8, .METH_1, .METH_2, .METH_3, .METH_4, .METH_5, .METH_6, .METH_7, .METH_8, .METH_9, .METH_10] := by
  decide +kernel

/-- The rules with no weight. -/
theorem without_weight : ids (allRules.filter (!·.has .weight)) =
    [.METH_1, .METH_2, .METH_3, .METH_4, .METH_5, .METH_6, .METH_7, .METH_8, .METH_9, .METH_10] := by
  decide +kernel

/-- The rules whose ladder is written as running text and not as rungs. Every other ladder
    rises from 0 to 10 and holds rung 5. -/
theorem ladder_not_in_rungs : ids (allRules.filter (!ladderOk ·)) =
    [.PERF_1, .PERF_2, .PERF_3, .PERF_4, .PERF_5] := by decide +kernel

/-- The rules that hold a bold line which is none of the eight known labels. -/
theorem unknown_label : ids (allRules.filter (·.has .other)) = [.CRAFT_11, .PERF_2] := by decide +kernel

/-- The count of references from a rule to a rule. Each one names a constructor of `RuleId`,
    so none can point at a rule that does not exist. -/
theorem reference_count : ((allRules.map (·.refs.length)).foldl (· + ·) 0) = 515 := by decide +kernel

/-! ## Values

The kernel never reads a sentence letter by letter here: that costs gigabytes of memory for one
long sentence. It compares numbers and constructors only. A citation holds no number of its own:
its numbers are drawn from the value when the rule file is generated. -/

/-- A citation is well formed when its form exists and its slots are 0, 1, ..., n-1 in order,
    n being the count of numbers of that form. Its sentence then shows every number of the
    value, once and in order, and can show no other number. -/
def citeOk (c : ValueId × Nat × List Nat) : Bool :=
  match c.1.get.forms[c.2.1]? with
  | some f => c.2.2 == List.range f.length
  | none => false

/-- The citations that are not well formed. -/
def badCites (rs : List Rule) : List (RuleId × ValueId) :=
  (rs.map fun r => (r.cites.filter (!citeOk ·)).map fun c => (r.id, c.1)).flatten

/-- Every citation shows exactly the numbers of its value. -/
theorem citations_show_their_value : badCites allRules = [] := by decide +kernel

/-- The values that no sentence cites. -/
def cited (rs : List Rule) : List ValueId := (rs.map fun r => r.cites.map (·.1)).flatten

/-- The values that the rules cite, as the kernel computes them once. The kernel does not share a closed term between uses: with the list written out
    it computes `cited allRules` once (here) and not once for each of the values (below). A rule service rewrites this list when the rules change; a
    list that is not the true one fails this theorem. -/
def citedList : List ValueId := [
  .affordTopCompetitors, .affordStagedReleaseCycles, .affordTopCompetitors, .affordStagedReleaseCycles,
  .affordNonHoverDifferentiators, .affordNonHoverDifferentiators, .affordStyleDimensionsDiffer,
  .affordStyleDimensionsDiffer, .affordDisabledOpacity, .affordStyleDimensionsDiffer,
  .affordStyleDimensionsDifferTarget, .affordStateChannelsTarget, .affordPliancyStates, .affordPliancyStates,
  .affordPliancyStates, .affordHitAreaTouch, .affordHitAreaPointer, .affordHitAreaAbsolute, .affordTargetGap,
  .affordOppositeGap, .affordHitAreaTouch, .affordHitAreaPointer, .affordHitAreaAbsolute, .affordTargetGap,
  .affordOppositeGap, .affordEdgeMargin, .affordEdgeSides, .affordHitAreaTouch, .affordHitAreaPointer,
  .affordHitAreaAbsolute, .affordTargetGap, .affordHitAreaTouch, .affordHitAreaPointer, .affordTargetGap,
  .affordHitAreaAbsolute, .affordHitAreaTouch, .affordHitAreaPointer, .affordHitAreaAbsolute,
  .affordTargetGap, .affordOppositeGap, .affordEdgeMargin, .affordEdgeSides, .affordMappingTwist,
  .affordEffectsPerControl, .affordMappingTwist, .affordMappingTwist, .affordEffectsPerControl,
  .affordEffectsPerControl, .affordUniversalIcons, .affordButtonLabelWords, .affordKeycapRadius,
  .affordUniversalIcons, .affordButtonHeights, .affordSecondaryActions, .affordPrimaryFills,
  .affordButtonHeights, .affordSecondaryActions, .affordPrimaryFills, .affordPrimaryFills,
  .affordSecondaryActions, .affordClicksToHome, .affordWayfindingDepth, .affordClicksToHome,
  .affordWayfindingDepth, .affordClicksToHome, .affordWayfindingDepth, .affordWayfindingDepth,
  .affordFlickVelocity, .affordDragDirectionPx, .affordHoldConfirmSeconds, .affordHoldSnapBackMs,
  .craftFirstImpressionMs, .craftBeautyEaseCorrelation, .craftSpacingSampleMin, .craftSpacingScale,
  .craftSpacingScale, .craftBeautyEaseCorrelation, .craftAxesConsistent, .craftGradientHueSpan,
  .craftGradientHueSpan, .craftSideBarWidth, .craftGradientSurfaces, .craftGradientHueSpan,
  .craftGradientHueSpan, .craftPropositionalDensity, .craftPropositionalDensity, .craftDiagramNodesMax,
  .craftDiagramSpokesMax, .craftDiagramLabelWords, .craftPropositionalDensity, .craftMeaningsPerElement,
  .craftPropositionalDensity, .craftPropositionalDensity, .craftMutedSaturationBand, .craftEmptyAreaShareMax,
  .craftEmptyAreaShareMax, .craftIconUpscaleChunky, .craftIconUpscaleMax, .craftScreenshotTextMin,
  .craftImageEdgeDelta, .craftCutoutClipPoints, .craftSvgScenePrimitives, .craftSvgSceneSize,
  .craftImageWashAlpha, .craftImageOpacityMin, .craftPhoneCropSafe, .craftIconNativeGrids,
  .craftIconUpscaleChunky, .craftIconUpscaleMax, .craftScreenshotTextMin, .craftExtractedMovesMin,
  .colorTextContrastNormal, .craftLockTraits, .craftLockBorrowed, .settingFieldBlobCount,
  .settingFieldBlobBlur, .settingFieldReach, .settingGlassFill, .settingGlassFillDark, .settingGlassBlur,
  .settingPhotoBarOpacity, .settingGradientHueSpan, .settingShowcaseGradientStops, .settingShowcaseGrain,
  .settingAreaFill, .settingRadiusTagMedium, .settingRadiusControlMedium, .settingRadiusCardMedium,
  .settingRadiusPanelMedium, .settingRadiusControlSmall, .settingRadiusCardSmall, .settingRadiusCardLarge,
  .settingIconStroke, .settingIconSizes, .craftIconStrokeRegular, .craftIconStrokeMedium,
  .craftIconStrokeRegular, .craftIconStrokeMedium, .craftIconSizeToText, .craftIconSizeBodyText,
  .craftIconSizeSubheadText, .craftIconSizeHeadingText, .craftIconStrokeBold, .colorRelatedSetMin,
  .colorRelatedSetMin, .colorGreyShades, .colorPrimaryShades, .colorPrimaryHueCount, .colorSemanticShades,
  .colorGreyShades, .colorPrimaryShades, .colorSemanticShades, .colorChartRoles, .colorGreyShadesPass,
  .colorGreyShades, .colorPrimaryHueCount, .colorPrimaryShades, .colorSemanticShades, .colorAccentMax,
  .colorNeutralShareApp, .colorStrongTextShareMax, .colorAccentAreaShareMax, .colorCommittedShare,
  .colorFullPaletteRoles, .colorEntityHuesMax, .colorCategoryHuesMax, .colorFieldBlobs, .colorFieldReach,
  .colorFieldBlurMin, .colorHueMerge, .colorScreenHues, .colorAccentMax, .colorAccentTarget,
  .colorLightnessMid, .colorHueRotationRule, .colorShadeScaleTest, .colorHueRotationMax,
  .colorHueRotationMax, .colorGreySatNever, .colorGreySatNever, .colorGreySatBand, .colorGreyHueCool,
  .colorGreyHueWarm, .colorInkNever, .colorTextOpacityMin, .colorSecondTextTier, .colorGreyNeutralSpreadDark,
  .colorGreyNeutralSpreadLight, .colorGreySatNever, .colorGreySatNever, .colorGreyHueCool, .colorGreyHueWarm,
  .colorGreySatBand, .colorGreySatBand, .colorGreyHueCool, .colorGreyHueWarm, .colorTextContrastNormal,
  .colorTextContrastLarge, .colorTextContrastNormal, .colorNormalTextPx, .colorTextContrastLarge,
  .colorLargeTextPt, .colorBoldTextPt, .colorTextContrastNormalAAA, .colorTextContrastLargeAAA,
  .colorReadingContrast, .colorHueRotationMax, .colorBrightHueAngles, .colorTextContrastNormal,
  .colorNonTextContrast, .colorTextContrastNormal, .colorMidToneFill, .colorTextContrastNormal,
  .colorNormalTextPx, .colorTextContrastLarge, .colorLargeTextPt, .colorBoldTextPt, .colorHueRotationMax,
  .colorNonTextContrast, .colorReadingContrast, .colorTextContrastNormalAAA, .colorTextContrastLargeAAA,
  .colorSeriesMin, .colorChannelsFail, .colorChannelsMin, .colorMergedFail, .colorStatusHueGap,
  .colorSeriesMin, .colorChannelsMin, .colorHuesDimRule, .colorStatusHueDistance, .colorHuesDimMax,
  .colorHuesDimTarget, .colorDefaultHueBand, .colorTextContrastNormal, .colorNearBlackLightness,
  .colorTextContrastNormal, .colorTextContrastNormal, .colorTextContrastNormal, .colorHueNamedSemantics,
  .colorTokensOutOfRole, .colorRawLiteralsInComponents, .colorComponentsReadingPrimitives,
  .copyInstructionSentencesMax, .copyAuditWordReduction, .copyInstructionSentencesMax, .copySentenceLabels,
  .copyRepeatedStringFail, .copyRemovableSentences, .copyMaxCutRecovery, .copyInstructionSentencesMax,
  .copySentenceLabels, .copyRepeatedStringFail, .copyUnechoedSecondaryFacts, .copySpokenLabels,
  .copyAmpersandLabelMax, .copyHeadingWords, .copyFaqQuestionChars, .copyInternalLeaks, .copySpokenLabels,
  .copyExclamationsGuarded, .copyRegisterSwings, .copySampledScreens, .copyFaultTokens, .copyTaglineWords,
  .copyTaglineWords, .copyTaglineWordsOuter, .copyTaglineWordsOuter, .copyTaglineWordsOuter,
  .copyTaglineWords, .copyTaglineWords, .copySalesWords, .copySetPhrases, .copyLongDashes,
  .copyRebuttalSections, .copyFragmentHeadingsMax, .copyContrastFramesMax, .copySameLengthRun,
  .copyCardBodySpread, .copySalesWords, .copySetPhrases, .copyLongDashes, .copyLabelWordsMax,
  .copySentenceLabelsMax, .copySentenceLabelsMax, .xconTreatmentsPerRole, .xconDeviationCount,
  .xconVisualWords, .xconScreensShown, .xconPredictedScreen, .xconScreensShown, .xconVisualWords,
  .xconScreensShown, .xconVisualWords, .xconVisualWords, .xconScreensShown, .xconPredictedScreen,
  .xconComponentVariantsMax, .xconSampleValues, .xconStepDiffUnder, .typoStepMinApp, .xconStepDiffUnder,
  .xconComponentVariantsMax, .xconStepDiffUnder, .xconBlockEdges, .xconStepDiffUnder, .xconTokenMatch,
  .xconNearMiss, .xconNearMiss, .xconTokenMatch, .xconLabelOverlapFlag, .xconLabelOverlapFlag,
  .xconLabelOverlapMin, .xconUtilityItems, .xconPagesSampled, .xconUtilityItems, .xconPagesSampled,
  .xconUtilityItems, .xconUtilityItems, .xconUtilityItems, .xconUtilityItems, .xconFormatsPerDatum,
  .xconSiblingScreens, .xconTokenMatch, .xconSiblingScreens, .xconSiblingScreens, .xconTokenMatch,
  .dataSearchOrder, .dataOutlierTableMinValues, .dataPreattentiveVariables, .dataSearchOrder,
  .dataExceptionalEncodingChannelsMin, .dataPreattentiveVariables, .dataSearchOrder, .dataLabelValueRunMax,
  .dataLabelValueRunMax, .dataHeadlineChannelsMin, .dataLabelValueRunMax, .dataHeadlineComparisonWords,
  .dataAnnotationsMax, .dataAnnotationWords, .dataSparklineHeight, .dataComparatorsMin,
  .dataLegendRoundTripsMax, .dataDirectLabelSeriesMax, .dataMarkMeaningSeconds, .dataDirectLabelSeriesMax,
  .dataSortTableMinRows, .dataSortTableMinRows, .dataFilterCriteriaMet, .dataFilterCombinedConditionsMin,
  .dataFilterCriteriaThreshold, .dataFilterCriteriaCount, .dataFilterCriteriaMet, .dataFilterCriteriaMet,
  .dataTinyShare, .dataDeltaCap, .dataSmallBase, .dataRelativeTimeDays, .dataMutedDecimals,
  .dataRedundantChannelsMin, .dataCategoricalSeriesMin, .dataSingleChannelFails, .dataRedundantChannelsMin,
  .dataCategoricalSeriesMin, .dataRedundantChannelsMin, .dataCategoricalSeriesMin, .dataRedundantChannelsMin,
  .dataRedundantChannelsMin, .dataPieMaxParts, .dataNearEqualSlices, .dataPieMaxParts, .dataNearEqualSlices,
  .dataSeriesSplitLimit, .dataBarCapHeight, .colorNonTextContrast, .dataRateAxisRange, .dataYTicks,
  .dataXTicks, .dataLineWidth, .dataDayStepSpan, .dataAreaFillAlpha, .dataRankTrackHeight, .dataMeterTicks,
  .dataPieMaxParts, .dataPieMaxParts, .dataMonitorFigures, .dataMonitorViewport, .dataLeadChartMargin,
  .dataTooltipContributorsMax, .dataBulletRanges, .dataFlowStepsMax, .dataPartPillHeight,
  .densRareUseFrequency, .densMoreRevealGroupsMin, .densInitialOptionsMax, .densLaterStepStart,
  .densLaterStepControlsTarget, .densInitialOptionsMax, .densRareUseFrequency, .densInitialOptionsMax,
  .densInitialOptionsMax, .densLaterStepStart, .densRareUseFrequency, .densMoreRevealGroupsMin,
  .densInitialOptionsMax, .densLeakedLaterStepControlsMax, .densLaterStepStart,
  .densRareControlsFullWeightMax, .densLaterStepStart, .densRareUseFrequency, .densTrimCountNever,
  .densDenseParentSiblingsMin, .densGroupGapRatioMin, .spaceGroupRatio, .densTrimCountNever,
  .densMemoryChunkCount, .densMemoryChunkSize, .densMemoryChunkSpan, .densDenseParentSiblingsMin,
  .densGroupGapRatioMin, .densGroupGapRatioMin, .densDenseParentSiblingsMin, .densGroupingCuesMin,
  .densGroupGapRatioMin, .densTrimCountNever, .densMemoryChunkCount, .densMemoryChunkSize,
  .densMemoryChunkSpan, .densRemovableTarget, .densNoiseCategoriesPass, .densFlaggedPairsTarget,
  .densNoiseCategoriesPass, .densRemovableMax, .densNoiseCategoriesPass, .densRemovableMax,
  .densNoiseCategoriesMax, .densPdRedesignMax, .densGlanceSecondsMax, .densLaterStepControlsTarget,
  .densGlanceSecondsMax, .densGlanceSecondsMax, .densCompetingCtasMin, .densAccretionPeriodsMin,
  .densAccretionOwnersMin, .densAccretionPeriodsMin, .densAccretionOwnersMin, .densCompetingMax,
  .densAccretionPeriodsMin, .densAccretionOwnersMin, .densAvoidableExciseTarget, .densInternalLeaksTarget,
  .densFrequentTapsMax, .densRareTapsMin, .densAuditedTopTasks, .densFrequentTapsMax, .densFrequentTapsMax,
  .densAuditedTopTasks, .depthCuesPerControl, .depthShadowScaleSteps, .depthSoftShadowAlpha,
  .depthShadowStepsMin, .depthSoftShadowAlphaMax, .depthShadowStepsMin, .depthSolidShadowBlur,
  .depthCuesPerPanel, .depthDistinguishingDimensions, .depthDistinguishingDimensions, .depthModalDim,
  .depthModalDim, .dialogModalTasksPerSession, .dialogTerminatingButtons, .dialogTerminatingButtons,
  .dialogPrimaryActionsMax, .dialogScrollDumpItems, .dialogFeatureRichItems, .dialogScrollDumpItems,
  .dialogPrimaryActionsMax, .dialogPrimaryActionsMax, .dialogFeatureRichItems, .dialogNestingDepth,
  .dialogNestedModalCount, .dialogNestingDepth, .dialogNestingDepth, .dialogAnchorVisible,
  .dialogPinnedIntersections, .dialogAnchorVisible, .dialogAnchorVisible, .dialogAnchorVisible,
  .dialogPinnedIntersections, .dialogAnchorVisible, .dialogStepsWithoutExit, .dialogCancelableOpSeconds,
  .dialogCancelEffectSeconds, .dialogDeepStateLevels, .dialogWayfindingOnDeep, .dialogCancelableOpSeconds,
  .dialogCancelEffectSeconds, .dialogDeepStateLevels, .dialogCancelableOpSeconds, .dialogCancelEffectSeconds,
  .dialogDeepStateLevels, .dialogToastSeconds, .dialogToastStackMax, .dialogToastSeconds,
  .dialogToastStackMax, .emptyInstructionSentencesMax, .emptyTourSteps, .emptyInstructionSentencesMax,
  .emptyGuidanceExamplesMin, .emptyStoryElements, .emptyStoryElements, .emptyStoryElements,
  .emptyStoryElements, .emptyStoryElements, .emptyStoryElementsPass, .emptyStoryElements,
  .emptyStoryElements, .emptyStoryElements, .emptyStoryElements, .emptyStoryElements,
  .errCatADialogsRemaining, .errCatADialogsRemaining, .errFormatVariantsAccepted, .errActionOptions,
  .errChecklistParts, .errChecklistParts, .errChecklistPartsRung5, .errChecklistParts, .errChecklistParts,
  .errActionOptions, .errConfirmRate, .errConfirmRate, .errConfirmSteps, .errConfirmSteps, .errUndoDepth,
  .errLongOpSeconds, .errCancelSeconds, .errUndoDepth, .errLongOpSeconds, .errCancelSeconds,
  .errLongOpSeconds, .errUndoDepth, .errBulkUndoEntries, .errCancelSeconds, .errCriticalChannels,
  .errStringExpansion, .errCriticalChannels, .errCriticalChannels, .errStringExpansion, .feedInstantUnder,
  .feedSubtleCueAbout, .feedProgressRange, .feedLongWaitAbove, .feedNoSpinnerUnder, .feedNoSpinnerUnder,
  .feedLoaderMinimum, .feedInstantAtMost, .feedSubtleCueAtMost, .feedProgressAtMost, .feedLongWaitAbove,
  .feedAckLatencyMax, .feedAckPercentile, .feedIndicatorAbove, .feedLongWaitAbove, .feedNoSpinnerUnder,
  .feedTierCount, .feedAckLatencyMax, .feedAckPercentile, .feedLongWaitAbove, .feedWaitAbout, .feedWaitAbove,
  .feedClsTest, .feedBlankMax, .feedImageFadeAbout, .feedResponseTypical, .feedClsPass, .feedLongWaitAbove,
  .feedTransitionAtMost, .feedShowcaseEntrance, .feedShowcaseStep, .feedTransitionAtMost, .feedRapidInputs,
  .feedDailyUsesFrequent, .feedFrequentMotionMax, .feedPressHoverDuration, .feedTooltipDuration,
  .feedPopoverDuration, .feedTransitionAtMost, .feedOverlayDuration, .feedDataTransitionDuration,
  .feedRollingNumberMax, .feedShowcaseEntrance, .feedExitShorter, .feedEntranceScaleMin, .feedResizeDuration,
  .feedPageSlideAbout, .feedCrossFadeSum, .feedTransitionBlur, .feedTextSwapShift, .feedDropdownShift,
  .feedDrawerTravelMax, .feedExitBlur, .feedExitRise, .feedExitDuration, .feedExitEnterDuration,
  .feedRowSlide, .feedRowEnterDuration, .feedRowCollapseDuration, .feedSmallContainerShift,
  .feedPopoverStartScale, .feedModalStartScale, .feedOverlayEnterDuration, .feedOverlayExitDuration,
  .feedTransitionAbout, .feedTransitionAtMost, .feedOverlayDuration, .feedTransitionAtMost,
  .feedFocusRingWidth, .feedFocusRingOffset, .feedFieldRing, .feedPressScaleTactile, .feedFocusRingMin,
  .feedFocusRingOffset, .feedPressScaleTactile, .feedHoverMoveMax, .feedShowcasePhotoZoom,
  .colorNonTextContrast, .feedFocusRingMin, .feedFocusRingOffset, .colorNonTextContrast, .feedIndicatorAbove,
  .feedStateChannels, .feedStateChannels, .feedTokenDurations, .feedTokenDistances, .feedSpringResponse,
  .feedSpringBounce, .feedSpringStiffness, .feedSpringDamping, .feedHoverMoveMax, .feedHoverMoveMax,
  .feedHoverMoveMax, .feedLoadEntrancesMax, .feedLoadEntrancesMax, .feedEntranceRise, .feedStaggerStep,
  .feedStaggerGroupAbout, .feedBlankTextMax, .feedListStaggerMax, .feedStaggeredItemsMax, .feedChunkStagger,
  .feedChunkRise, .feedChunkBlur, .feedChunkDuration, .feedWordStagger, .feedLoadEntrancesMax,
  .feedScrollFreezeMax, .feedScrollFreezeMax, .feedAutoMotionPause, .feedAutoMotionPause,
  .feedAutoMotionPause, .feedArrivalTintFade, .feedTicksPerAct, .formRecallValuesTarget, .formEdgeStringsMin,
  .formEdgeStringsMin, .formEdgeStringsMin, .formHintSizeGap, .formHintSizeGapNever, .formHintSizeGap,
  .formHintSizeGap, .formHintSizeGap, .formRejectedSuggestions, .formRejectedSuggestions,
  .formTierPickerOptionsMax, .formRangeMonthRows, .formRepeatedObjectsMin, .formRepeatedObjectsMin,
  .formLanguagesMin, .formLanguagesMin, .formLanguagesMin, .formTouchFieldText, .formOneColumnBelow,
  .formTouchFieldText, .formOneColumnBelow, .formRapidSubmitClicks, .feedNoSpinnerUnder,
  .gestGroupGapRatioStrict, .spaceGroupRatio, .gestGroupGapRatioPass, .gestGroupGapRatioPass,
  .gestGroupGapRatioStrict, .gestHueCountMax, .gestHueCountPass, .gestHueCountTarget,
  .gestChunkGroupMinItems, .gestGroupingCueCountMin, .gestGroupGapRatioPass, .spaceGroupRatio,
  .gestMemoryChunkCount, .gestMemoryChunkSize, .gestMemoryChunkCount, .gestDividerStrength,
  .colorNonTextContrast, .gestChunkGroupMinItems, .gestChunkGroupMinItems, .gestGroupingCueCountMin,
  .gestGroupGapRatioPass, .gestMemoryChunkCount, .gestMemoryChunkSize, .gestMemoryChunkCount,
  .gestNavGroupingMinItems, .gestNavMythCutCount, .spaceGroupRatio, .gestNavGroupingMinItems,
  .gestNavMythCutCount, .gestNavGroupingMinItems, .gestGroupGapRatioPass, .gestOrientationPopoutMin,
  .gestRadialSpacingMin, .gestRadialSpacingMin, .gestRadialSpacingMin, .gestRadialTickIncrement,
  .gestRadialSpacingMin, .gestRadialSpacingMin, .gestOrientationPopoutMin, .hierVisualRankDefectMin,
  .hierEqualTreatmentCollisionsTarget, .hierIdenticalDataPointsFail, .hierSizeRatioLeverMin,
  .hierSecondaryElementsCount, .hierIdenticalDataPointsFail, .hierEqualTreatmentCollisionsTarget,
  .hierEqualLeversMin, .hierSizeRatioLeverMin, .hierFontSizeRatioFlag, .hierFontSizeRatioCompressed,
  .hierFontWeightsMax, .hierGreyShadesMax, .hierFontSizeRatioFlag, .hierFontSizeRatioFlag,
  .hierFontWeightsLeverMin, .hierGreyShadesLeverMin, .hierFontSizeRatioCompressed, .hierFontWeightsMax,
  .hierGreyShadesMax, .hierFontWeightsPairTarget, .typoFontWeightsNever, .typoWeightsHeavy,
  .hierContrastGapSiblingsFlag, .hierContrastGapSiblingsFlag, .hierLabelValueFieldsMin,
  .hierUnresolvedLabelPairsTarget, .hierLabelValueFieldsMin, .hierUnresolvedLabelPairsTarget,
  .hierUnresolvedLabelPairsTarget, .hierBorderWiden, .hierBorderLightnessStepMax, .hierBorderWiden,
  .hierBorderLightnessStepMax, .hierBorderWiden, .hierChannelsDifferMin, .hierLongListItemsMin,
  .hierConsequentialItemPosition, .hierBuriedPositions, .hierLongListItemsMin, .hierChannelsDifferMin,
  .hierLongListItemsMin, .hierConsequentialItemPosition, .hierTopEmphasisElementsMax,
  .hierEmphasisShareDilutionBand, .hierEmphasisShareKrugMax, .hierTopEmphasisElementsMax,
  .hierEmphasisShareMax, .hierPeerOptionsMin, .hierPriorityMarkersMin, .hierPeerOptionsMin,
  .hierPriorityMarkersMin, .hierFocalPointsOutsidePathMax, .hierFocalPointsOutsidePathMax,
  .hierFocalPointsOutsidePathMax, .hierFocalPointsOutsidePathMax, .layRegionWeightRatioMax,
  .layFocalPointsMax, .layTileFillMin, .layRegionWeightRatioMax, .layRegionWeightRatioMax,
  .layRegionWeightRatioMax, .layFocalPointsMax, .layFocalPointsMax, .layThirdsIntersections,
  .layNaturalWidth, .layShellWidth, .layNaturalWidth, .layStretchViewport, .layLineLength,
  .layWideCheckViewports, .layShellWidth, .layWideCheckViewports, .layShellWidth, .layFormPageCap,
  .layNaturalWidth, .layStretchViewport, .layLineLength, .layLineLength, .layGridEdgeValues,
  .layLabelEdgeRows, .layLabelEdgeSpread, .layTilesPerRow, .layTileHeightSpread, .layTileColumnSteps,
  .layTileStepWidths, .layGridEdgeValues, .layGridEdgeValues, .layGridEdgeValues, .layHeadlineRatioDesktop,
  .layHeadlineRatioMobile, .layPhoneScaleMin, .layHeadlineRatioDesktop, .layHeadlineRatioMobilePass,
  .layHeadlineRatioMobile, .layHeadlineRatioMobile, .layPercentileBand, .layPercentileBand,
  .layFigureGroundCuesMin, .layFigureGroundCues, .layFigureGroundCues, .layFigureGroundCues,
  .layFigureGroundCues, .layFigureGroundCues, .layFigureGroundCuesMin, .layFigureGroundCues,
  .layFigureGroundCuesMin, .layFigureGroundCues, .layFigureGroundCues, .layFigureGroundCues,
  .layTextExpansion, .layPercentileBand, .layTextExpansion, .layPercentileBand, .layNarrowViewports,
  .layOverlapMax, .layTextExpansion, .layTextExpansion, .layPercentileBand, .layNarrowViewports,
  .layPercentileBand, .layPercentileBand, .layLateControlsMax, .layLateStepFrom, .layLateControlsMax,
  .layLateStepFrom, .layPeerCardGridMin, .layPeerCardGridMin, .layEdgeBleedMin, .layEdgeBleedMin,
  .layTabletViewports, .layTabletViewports, .layFoldCutMin, .layFadeClearMin, .layFoldCutMin,
  .layEdgeBleedMin, .layFoldCutMin, .layoutTabletColumns, .layoutOrientationLocks, .navLocateSeconds,
  .navHeroNamingSeconds, .navLocateSeconds, .navHeroNamingSeconds, .navHeroNamingSeconds,
  .navWayfindingDepth, .navWayfindingMin, .navWayfindingDepth, .navWayfindingDepth, .navWayfindingDepth,
  .navAppTopItems, .navWayfindingDepthApp, .navSideBarMinWidth, .navTopCategories, .navGroupCueItems,
  .navGroupSpacingRatio, .spaceGroupRatio, .navAppTopItems, .navWayfindingDepthApp, .navLabelWords,
  .navLabelLineWidth, .navTabletWidths, .spaceTouchFloor, .navPhoneWidth, .navGroupCueItems,
  .navTopCategories, .navFacetSetSize, .navTopCategories, .navGroupCueItems, .navGroupSpacingRatio,
  .navFacetSetSize, .navAppTopItems, .navWayfindingDepthApp, .navUtilityCount, .navDiffPageSample,
  .navUtilityCount, .navDiffPageSample, .navUtilityCount, .navUtilityCount, .navUtilityCount,
  .navLocationChannels, .navLocationChannels, .navLocationChannels, .navNameMatchOverlap, .navScrollRestore,
  .navNameMatchOverlap, .navNameMatchOverlap, .navLowerLevels, .navReferenceLevel, .navReferenceLevel,
  .navReferenceLevel, .navCompareLevel, .navReferenceLevel, .navReferenceLevel, .navReferenceLevel,
  .navReferenceLevel, .navReferenceLevel, .navReferenceLevel, .navCompareLevel, .navFlowMinSteps,
  .navFlowMinSteps, .navFlowMinSteps, .navFlowMinSteps, .navPagesSharingTitle, .perfLcpSeconds, .perfInpMs,
  .perfClsMax, .perfFieldPercentile, .perfTransferWarnKiB, .perfTransferFailKiB, .perfScriptWarnKiB,
  .perfScriptFailKiB, .perfStyleWarnKiB, .perfStyleFailKiB, .perfMedianLoads, .perfSearchDebounceMs,
  .perfImageQuality, .perfImageScaleMax, .perfHeroImageKiB, .perfPhotoKiB, .perfHighPriorityImages,
  .perfFontFilesMax, .perfFontFilesMax, .perfFrameMs, .perfFpsMin, .perfWebglContextsMax, .perfPixelRatioMax,
  .perfFrameMs, .perfListVirtualiseFrom, .perfListTestRows, .perfCriticalFontsUnloaded,
  .methFirstActionSeconds, .methFirstActionSeconds, .methReviewPercentileBounds, .methReviewFixtureItemsMin,
  .methSlowReplaySpeed, .methMotionFrames, .methCaptureFps, .spacePaddingProbe, .spaceBandSpacious,
  .spaceBandStandard, .spaceBandDense, .spaceDensityPanelPad, .spaceDensityCardPad, .spaceDensityPageEdge,
  .spaceDensitySectionGap, .spaceDensityNavRow, .spaceDensityNavRowGap, .spaceDensitySideBar,
  .spaceDensityTopBar, .spaceSpaciousSectionGap, .spaceSpaciousCardPad, .spaceSpaciousCardPadPhone,
  .spaceSpaciousHeadingGap, .spaceSpaciousHeadingGapPhone, .spaceSpaciousHeroGap, .spaceSpaciousHeroGapPhone,
  .spaceSampledContainers, .spacePaddingProbe, .spaceStepGrowth, .spaceGridUnit, .spaceStepGrowth,
  .spaceSampledValues, .spaceGridUnit, .spaceScaleRequiredSteps, .spaceNudgeMax, .spaceStepGrowth,
  .spaceStepGrowth, .spaceSampledValues, .spaceDistinctSet, .spaceStepGrowth, .spaceNearDupTol,
  .spaceNearDupPairs, .spaceRadiusPaddingLimit, .spaceIconPadDelta, .spaceNestedRadiusMin, .spaceNearDupTol,
  .spaceNearDupPairs, .spaceNearDupPairs, .spaceGroupRatio, .gestGroupGapRatioPass, .spaceGroupRatio,
  .spaceGroupRatio, .spaceTouchFloor, .spaceAdjGap, .spaceOppositeGap, .spacePointerFloor, .spaceNeverUnder,
  .spaceTouchFloor, .spaceAdjGap, .spaceOppositeGap, .spaceNearTouching, .spacePointerFloor,
  .spaceNeverUnder, .spaceTouchFloor, .spaceTouchFloor, .spaceTouchFloor, .spaceTouchFloor, .spaceAdjGap,
  .spaceTouchFloor, .spaceTouchFloor, .spaceTouchFloor, .spacePointerFloor, .spaceNeverUnder, .spaceAdjGap,
  .spaceOppositeGap, .spaceBigTarget, .spaceTextInsetMin, .spaceWindowEdgeMin, .spaceTextInsetMin,
  .spaceTextInsetTarget, .spaceWindowEdgeMin, .spaceWindowEdgePhone, .spacePhoneWidthMax,
  .spaceSideMarginDelta, .spaceMarginCheckWidths, .spaceTextInsetMin, .spaceTextInsetTarget,
  .tableVirtualiseRows, .tableListDiffMinItems, .tableDiffPerRowMin, .tableRowStandard, .tableRowDense,
  .tableCellPadding, .spacePointerFloor, .spaceTouchFloor, .tableVirtualiseTestRows, .tableDomRowNodesMax,
  .tableRankedListMax, .tableSameNameSetMin, .tableSameNameMax, .tableListDiffMinItems, .tableSameNameSetMin,
  .tableSameNameMax, .tableSortMinRows, .tableSortMinRows, .tablePositionMinItems, .tableCritEndPosition,
  .tableMidPosFrom, .tableMidPosToOffset, .tablePositionMinItems, .tableCritEndPosition,
  .tableSelectedCuesMin, .tableSelectedCuesMin, .tableSelectedTint, .tableSelectedRing,
  .tableSelectedRingAlpha, .tableSelectedCuesMin, .typoTypefaces, .typoFontWeightsApp, .typoBodyMinSize,
  .typoTextFloor, .typoTextFloor, .typoTitleRatio, .typoPageTitleRatio, .typoTileFigureRatio,
  .typoHeroFigureRatio, .typoSizeCountApp, .typoTypefaces, .typoSizeCountMax, .typoStepMin,
  .typoSizeCountApp, .typoLabelRatio, .typoTextFloor, .typoTitleRatio, .typoPageTitleRatio,
  .typoTileFigureRatio, .typoHeroFigureRatio, .typoTopTextRatioMin, .typoStepMinApp, .typoStepMin,
  .typoFontWeightsApp, .typoFontWeightsNever, .typoLightWeightMinSize, .typoCapsSpacing,
  .typoNegTrackingMinSize, .typoTightHeadingMin, .typoHeadingSpacing, .typoTrackingFloor, .typoWeightsLight,
  .typoWeightsLight, .typoLightAccentRolesMax, .typoWeightsHeavy, .typoWeightsHeavy, .typoCjkHeadingWeight,
  .typoCjkWeightCountMax, .typoDisplaySize, .typoHeroHeadline, .typoHeroHeadlinePhone, .typoHeroLeading,
  .typoHeadingLevelRatio, .typoWideLayoutFrom, .typoHeadingLevelRatio, .typoDisplaySize, .typoStepMin,
  .typoTypefaces, .typoSizeCountMax, .typoStepMin, .typoNearDupGap, .typoTypefaces, .typoSizeCountMax,
  .typoStepMin, .typoNearDupGap, .typoSizeCountApp, .typoLabelRatio, .typoTextFloor, .typoTitleRatio,
  .typoPageTitleRatio, .typoHeroFigureRatio, .typoStepMinApp, .typoScaleStepsBest, .typoFontWeightCountBest,
  .typoSizeCountApp, .typoStepMinApp, .typoHeroFigureRatio, .typoFontWeightsApp, .typoHeadlineLeading,
  .typoBodyLeading, .typoBodyLeadingFloor, .typoWideMeasure, .typoWideLeadingMin, .typoBodyLeading,
  .typoHeadlineMinSize, .typoHeadlineLeadingBand, .typoBodyLeading, .typoLeadingOverSize,
  .typoBodyLeadingFloor, .typoBodyLeadingBand, .typoArabicLeading, .typoArabicLeading, .typoHebrewLeading,
  .typoHebrewLeading, .typoHebrewLeading, .typoCjkBodyLeading, .typoWideMeasure, .typoHeadlineMinSize,
  .typoBodyLeading, .typoWideLeadingMin, .typoWideLeadingMin, .typoLeadingOverSize, .typoWideMeasure,
  .typoWideLeadingMin, .typoHeadlineMinSize, .typoHeadlineLeadingMax, .typoLeadingOverSize,
  .typoBodyLeadingFloor, .typoLeadingOverSize, .typoWideLeadingMin, .typoHeadlineLeadingBand,
  .typoCenteredLines, .typoCenteredLines, .typoWrapCheckWidths, .typoCenteredHeadlineLines,
  .typoPageTitleLines, .typoCenteredBlockShare, .typoLabelCentreOffset, .typoOpticalShift,
  .typoCenteredLines, .typoCenteredLines, .typoCenteredLines, .typoLineLength, .typoReadingLineLength,
  .typoLineLength, .typoReadingLineLength, .typoParagraphWidth, .typoParagraphWidthTypical,
  .typoTableRowLength, .typoLineLength, .typoParagraphWidth, .typoReadingLineLength, .typoProseMinSize,
  .typoBodySizePt, .typoTextFloor, .typoReadingContrast, .typoLeadingOverSize, .typoProseMinSize,
  .typoCompactMetaFloor, .colorTextContrastNormal, .typoCompactMetaWeight, .typoCompactBodyMin,
  .typoProseMinSize, .typoBodySizePt, .typoReadingContrast, .typoLeadingOverSize, .typoLoudLinksMax,
  .typoLoudLinksMax, .typoLoudLinksMax, .typoLinkDenseMax, .typoSampleWords, .typoSampleWords,
  .typoGradeTolerance, .typoGradeTolerance, .typoGradeTolerance, .typoActiveVoiceMin, .typoDisplaySize,
  .typoDisplayMinPhone, .typoFontWeightCount, .a11yNamelessControls, .a11yNamelessControls,
  .a11yMissingAlternatives, .a11yTopHeadingsPerPage, .a11yHeadingLevelStep, .a11yTopHeadingsPerPage,
  .a11yHeadingLevelStep, .a11yKeyboardWidths, .a11yTabindexMax, .a11yTabindexMax, .a11yUnannouncedMessages,
  .a11yUnannouncedMessages, .a11yZoomLevel, .a11yZoomLevel, .a11yZoomLevel, .a11yZoomLevel,
  .a11yMainLandmarks, .a11yUnlabelledRepeatedLandmarks, .showFirstScreenSize, .showEmptyBandShare,
  .showEmptyBandShare, .showHeroCentreOffset, .showHeroCentreOffset, .choicePhoneColumns,
  .choiceTabletColumns, .choiceDesktopColumns, .choiceMenuShare, .choiceFootPlaces, .choiceViewsSmall,
  .choiceViewsDesktop, .choiceOpenLayers, .assistSourcePresses, .diagramLineBend, .diagramStressedParts,
  .compStrongestPieces, .compActsWritten, .compItemTextLines
]

theorem cited_list : cited allRules = citedList := by decide +kernel

theorem every_value_cited : (ValueId.all.filter fun v => !((cited allRules).contains v)) = [] := by
  rw [cited_list]; decide +kernel

end DesignRules
