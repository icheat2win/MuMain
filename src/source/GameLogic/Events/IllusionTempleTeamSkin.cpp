#include "stdafx.h"

#include "GameLogic/Events/IllusionTempleTeamSkin.h"

namespace
{
bool IsInRange(int modelType, int first, int last)
{
    return modelType >= first && modelType <= last;
}
} // namespace

namespace GameLogic::Events
{
bool IsIllusionTempleTeamSkin(int subType)
{
    return subType == MODEL_CURSEDTEMPLE_ALLIED_PLAYER || subType == MODEL_CURSEDTEMPLE_ILLUSION_PLAYER;
}

bool IsHiddenOnIllusionTempleTeamSkin(int modelType)
{
    return IsInRange(modelType, MODEL_WING, MODEL_WINGS_OF_DARKNESS)                      // 1st and 2nd wings
           || IsInRange(modelType, MODEL_WING_OF_STORM, MODEL_WING_OF_DIMENSION)          // 3rd wings
           || IsInRange(modelType, MODEL_SMALL_CAPE_OF_LORD, MODEL_LITTLE_WARRIORS_CLOAK) // small wings, capes
           || IsInRange(modelType, MODEL_CAPE_OF_FIGHTER, MODEL_CAPE_OF_OVERRULE);        // capes
}
} // namespace GameLogic::Events
