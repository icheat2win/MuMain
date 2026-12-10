#include "stdafx.h"
#include "doctest.h"

#include "GameLogic/Events/IllusionTempleTeamSkin.h"

using GameLogic::Events::IsHiddenOnIllusionTempleTeamSkin;
using GameLogic::Events::IsIllusionTempleTeamSkin;

TEST_CASE("Only the MU Allies and Illusion Sorcerer looks are team skins [gamelogic][events][illusion-temple]")
{
    CHECK(IsIllusionTempleTeamSkin(MODEL_CURSEDTEMPLE_ALLIED_PLAYER));
    CHECK(IsIllusionTempleTeamSkin(MODEL_CURSEDTEMPLE_ILLUSION_PLAYER));
    CHECK_FALSE(IsIllusionTempleTeamSkin(0));
}

TEST_CASE("The team skins keep weapons and shields [gamelogic][events][illusion-temple]")
{
    CHECK_FALSE(IsHiddenOnIllusionTempleTeamSkin(MODEL_SWORD));
    CHECK_FALSE(IsHiddenOnIllusionTempleTeamSkin(MODEL_BOW));
    CHECK_FALSE(IsHiddenOnIllusionTempleTeamSkin(MODEL_STAFF));
    CHECK_FALSE(IsHiddenOnIllusionTempleTeamSkin(MODEL_SHIELD));
}

TEST_CASE("The team skins leave out every wing and cape [gamelogic][events][illusion-temple]")
{
    CHECK(IsHiddenOnIllusionTempleTeamSkin(MODEL_WING));
    CHECK(IsHiddenOnIllusionTempleTeamSkin(MODEL_WINGS_OF_DARKNESS));
    CHECK(IsHiddenOnIllusionTempleTeamSkin(MODEL_WING_OF_STORM));
    CHECK(IsHiddenOnIllusionTempleTeamSkin(MODEL_CAPE_OF_FIGHTER));
    CHECK(IsHiddenOnIllusionTempleTeamSkin(MODEL_SMALL_CAPE_OF_LORD));
    CHECK(IsHiddenOnIllusionTempleTeamSkin(MODEL_SMALL_WINGS_OF_SATAN));
    CHECK(IsHiddenOnIllusionTempleTeamSkin(MODEL_LITTLE_WARRIORS_CLOAK));
}
