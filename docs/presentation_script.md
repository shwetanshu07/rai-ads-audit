# Presentation script

## Slide 1: Intro

Hello everyone. We are Michael and Shwetanshu. For our project we audited a model that predicts the poverty level of households in Costa Rica. The poorest families often cannot show proof of their income. So the model uses things like housing, assets and education instead. It was built for a Kaggle competition by the Inter-American Development Bank, which wanted a better way to find the households that need aid. We wanted to check if the model is accurate and fair enough for this.

## Slide 2: Data profiling

We first profiled the data. The households are in four classes, which are extreme poverty, moderate poverty, vulnerable and non-vulnerable. Only 7.5 percent are in extreme poverty. Education is most correlated with less poverty while while more dependents and children increase poverty

## Slide 3: The system we audit

We audit Will Koehrsen's solution from Kaggle. The author builds one row per household and selects 88 features with a random forest. LightGBM is then trained with 10-fold cross-validation to predict one of the four classes. We count extreme and moderate poverty as poor.


## Slide 4: Validating the author's score

Next we validated the author's score. The original run gave a macro F1 of 0.450 and our reproduction gave 0.453.

The author uses 10-fold cross-validation with early stopping. The validation fold is used to choose the number of training rounds and also to calculate the score. This is label leakage so the score comes out too high.

To remove this, we chose the number of rounds with 5-fold cross-validation inside the training folds and scored the model once on the validation fold. Macro F1 dropped to 0.423, which is close to the author's score of 0.427 on the Kaggle hidden test.



## Slide 5: Accuracy

Now we come to the outcomes. For an aid programme the worst mistake is missing a poor family so we looked at that first. The model misses 37 percent of poor households. Also, about half of the households it selects are not actually poor. If we look at each class, it gets 74 percent of the non-vulnerable households right but only around 40 percent in the two poorest classes. The overall accuracy is 61 percent whereas the majority baseline gets 65.7 percent. The model still does better on macro F1.

## Slide 6: Fairness

For fairness we mainly used exclusion error. The model misses 44 percent of poor households with a male head and 29 percent with a female head. It also misses more when the head is 60 or older or lives in an urban area. The model also misses 58 percent of poor one-person households and it selects 40 percent of rural households when only 27 percent are poor. Removing the gender-related features did not close the gap between male and female heads because the other features can still predict the head's sex.

## Slide 7: Stability

Next we tested how stable the results are. We trained the model eight times with different random seeds for the model and the cross-validation folds. The overall macro F1 stays between 0.43 and 0.45 and the main gaps between groups have the same direction in all eight runs.

But the predictions for individual households are less stable. 39 percent of poor households change between selected and not selected in at least one run so their aid decision can depend on the random seed. When we take the 20 percent of households where the model is least confident, only 35 percent of the predictions are correct. So these cases need a manual check.

## Slide 8: Explaining the predictions

We used SHAP to understand the predictions. The left chart shows that fewer phones per person, poor housing and less schooling increase the score for extreme poverty. There is also a feature which is the schooling of a male head. It is 0 for every female head so it raises their score no matter how much schooling they have. The right chart is a household that the model got wrong. This person is 22, lives alone and has 13 years of schooling. They are moderately poor but the model predicted non-vulnerable. They have no dependents and more schooling so the model saw them as less poor.

## Slide 9: Conclusion

To conclude, we would not deploy this model. It misses too many poor households and it does worse for some groups. For example, it misses 58 percent of poor one-person households. Some decisions also change when we only change the random seed. We have two main recommendations. First, give a higher cost to missing a poor household when training the model. Second, compare the model with the Proxy Means Test, which is the method used today to decide who gets aid. Even after these changes we think a person should make the final decision and families should be able to appeal. Thank you for watching.
