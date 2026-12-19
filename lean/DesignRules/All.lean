import DesignRules.Basic
import DesignRules.Lib.Completeness
import DesignRules.Lib.Crops
import DesignRules.Lib.DesignPrinciples
import DesignRules.Lib.ActionModelAndAffordances
import DesignRules.Lib.AestheticUsabilityAndCraft
import DesignRules.Lib.ColorAndShadeSystems
import DesignRules.Lib.CopyAndLanguage
import DesignRules.Lib.CrossSurfaceConsistency
import DesignRules.Lib.DataAndMoneyLegibility
import DesignRules.Lib.DensityAndProgressiveDisclosure
import DesignRules.Lib.DepthShadowLight
import DesignRules.Lib.DialogsPopoversOverlays
import DesignRules.Lib.EmptyStatesAndOnboarding
import DesignRules.Lib.ErrorsReversibilityUndo
import DesignRules.Lib.FeedbackStatusMotion
import DesignRules.Lib.FormsAndControls
import DesignRules.Lib.GestaltGrouping
import DesignRules.Lib.HierarchyAndFocalOrder
import DesignRules.Lib.LayoutBalanceComposition
import DesignRules.Lib.NavigationAndOrientation
import DesignRules.Lib.PerformanceAndSpeed
import DesignRules.Lib.ReviewMethodAndCalibration
import DesignRules.Lib.SpacingSystems
import DesignRules.Lib.TablesAndLists
import DesignRules.Lib.TypographySystems
import DesignRules.Lib.AccessibilityAndSemantics
import DesignRules.Lib.LanguageAndLocale
import DesignRules.Lib.ShowcasePages
import DesignRules.Lib.LayoutChoice
import DesignRules.Lib.AssistantAndGeneratedContent
import DesignRules.Lib.Diagrams
import DesignRules.Lib.ComponentLayout

namespace DesignRules

/-- Every rule file of the library. -/
def docs : List Doc := [
  Lib.Completeness.doc,
  Lib.Crops.doc,
  Lib.DesignPrinciples.doc,
  Lib.ActionModelAndAffordances.doc,
  Lib.AestheticUsabilityAndCraft.doc,
  Lib.ColorAndShadeSystems.doc,
  Lib.CopyAndLanguage.doc,
  Lib.CrossSurfaceConsistency.doc,
  Lib.DataAndMoneyLegibility.doc,
  Lib.DensityAndProgressiveDisclosure.doc,
  Lib.DepthShadowLight.doc,
  Lib.DialogsPopoversOverlays.doc,
  Lib.EmptyStatesAndOnboarding.doc,
  Lib.ErrorsReversibilityUndo.doc,
  Lib.FeedbackStatusMotion.doc,
  Lib.FormsAndControls.doc,
  Lib.GestaltGrouping.doc,
  Lib.HierarchyAndFocalOrder.doc,
  Lib.LayoutBalanceComposition.doc,
  Lib.NavigationAndOrientation.doc,
  Lib.PerformanceAndSpeed.doc,
  Lib.ReviewMethodAndCalibration.doc,
  Lib.SpacingSystems.doc,
  Lib.TablesAndLists.doc,
  Lib.TypographySystems.doc,
  Lib.AccessibilityAndSemantics.doc,
  Lib.LanguageAndLocale.doc,
  Lib.ShowcasePages.doc,
  Lib.LayoutChoice.doc,
  Lib.AssistantAndGeneratedContent.doc,
  Lib.Diagrams.doc,
  Lib.ComponentLayout.doc
]

/-- Every rule of the library, in the order of the files. -/
def allRules : List Rule := (docs.map Doc.rules).flatten

end DesignRules
