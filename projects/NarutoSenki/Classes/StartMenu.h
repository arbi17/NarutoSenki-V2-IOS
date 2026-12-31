#pragma once
#include "SelectLayer.h"
#include "CreditsLayer.h"
#include "UI/GameModeLayer.h"
#include "MyUtils/KTools.h"
#include "MyUtils/CCStrokeLabel.h"
#include "MyUtils/CCScrewLayer.h"

class StartMenu : public Layer
{
public:
	StartMenu();

	bool init();

	void onTrainingCallBack();
	void enterCustomMode();
	void enterTrainingMode();
	void enterSelectLayer();

	void onCreditsCallBack();
	void onExitCallBack();

	void onTrainingBtn(Ref *sender);
	void onNetworkBtn(Ref *sender);
	void onCreditsBtn(Ref *sender);
	void onExitBtn(Ref *sender);
	void onExitYes(Ref *sender);
	void onExitNo(Ref *sender);
	void onNewsBtn(Ref *sender);
	void onLoginBtn(Ref *sender);

	void setNotice();
	void update(float dt);

	void keyBackClicked();

	void setCheats(int cheats);

	CREATE_FUNC(StartMenu);

private:
	void onEnter();
	void onExit();

	void addFighter();
	void showTip(const char *key);

	Layer *exitLayer;
	CCLabelBMFont *noticeLabel;
	float noticeWidth = 0;
};
