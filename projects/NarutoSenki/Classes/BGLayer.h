#pragma once
#include "GameLayer.h"

class BGLayer : public Layer
{
public:
	Sprite *bgMap;

	void initBg(int mapId);
	void visit();

	CREATE_FUNC(BGLayer);
};
