#pragma once

// The team skins (MU Allies and Illusion Sorcerer) the players wear during the Illusion Temple event. They leave out
// the wings and capes of the equipment; weapons and shields stay.
namespace GameLogic::Events
{
// Whether a character's subtype is one of the Illusion Temple team skins.
bool IsIllusionTempleTeamSkin(int subType);

// Whether a team skin leaves out a linked model: the first, second and third wings, the capes and the small wings.
bool IsHiddenOnIllusionTempleTeamSkin(int modelType);
} // namespace GameLogic::Events
