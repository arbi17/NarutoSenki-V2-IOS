#pragma once
#include "Defines.h"
#include "GUI/CCScrollView/CCScrollView.h"

class CreditsLayer : public Layer, public cocos2d::extension::CCScrollViewDelegate
{
public:
	bool init();

	CREATE_FUNC(CreditsLayer);

private:
	struct Entry
	{
		string name;
		string work;
		string link;
	};
	struct Section
	{
		string title;
		vector<Entry> entries;
	};

	static vector<Section> loadSections();

	void addList();

	void scrollViewDidScroll(cocos2d::extension::CCScrollView *view);
	void scrollViewDidZoom(cocos2d::extension::CCScrollView *view) {}

	void onEnterTransitionDidFinish();

	void onReturnBtn(Ref *sender);
	void keyBackClicked();

	LayerColor *_scrollBar = nullptr;
};
