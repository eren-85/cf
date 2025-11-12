using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// Mağaza UI yöneticisi
/// </summary>
public class ShopManager : MonoBehaviour
{
    [Header("Referanslar")]
    public IAPManager iapManager;
    public BoosterInventory inventory;

    [Header("UI Panelleri")]
    public GameObject shopPanel;
    public Transform shopItemContainer;

    [Header("Shop Item Prefab")]
    public GameObject shopItemPrefab;

    private void Start()
    {
        CreateShopItems();
    }

    private void CreateShopItems()
    {
        // Mağaza öğelerini oluştur
        AddShopItem("Tek Devam Hakkı", "1 run devam hakkı", IAPManager.CONTINUE_1, "1 TL");
        AddShopItem("3'lü Devam Paketi", "3 adet devam hakkı", IAPManager.CONTINUE_3, "2 TL");
        AddShopItem("Mini Hızlandırıcı", "5 dk coin x1.5", IAPManager.BOOST_COIN_MINI, "1 TL");
        AddShopItem("Delik Takviye x3", "Max delik boyu +%50", IAPManager.BOOST_HOLEPLUS_3, "2 TL");
        AddShopItem("Günlük Mini Pass", "3 gün, coin +%20", IAPManager.PASS_MINI_3, "3 TL");
        AddShopItem("Haftalık Pass Lite", "7 gün, coin +%30", IAPManager.PASS_WEEKLY_7, "5 TL");
        AddShopItem("Başlangıç Seti", "5 devam + 1 kozmetik", IAPManager.STARTER_PACK, "3 TL");
        AddShopItem("Kozmetik Paketi", "6 parça kozmetik", IAPManager.COSMETIC_BUNDLE, "5 TL");
    }

    private void AddShopItem(string title, string description, string productId, string price)
    {
        // Basit shop item oluştur (gerçek UI'da prefab kullan)
        GameObject item = Instantiate(shopItemPrefab, shopItemContainer);

        // UI bileşenlerini doldur (örnek)
        Text titleText = item.transform.Find("Title").GetComponent<Text>();
        Text descText = item.transform.Find("Description").GetComponent<Text>();
        Text priceText = item.transform.Find("Price").GetComponent<Text>();
        Button buyButton = item.transform.Find("BuyButton").GetComponent<Button>();

        titleText.text = title;
        descText.text = description;
        priceText.text = price;

        buyButton.onClick.AddListener(() => OnBuyClicked(productId));
    }

    private void OnBuyClicked(string productId)
    {
        Debug.Log($"Satın alma isteği: {productId}");
        iapManager.BuyProduct(productId);
    }

    public void ShowShop()
    {
        shopPanel.SetActive(true);
    }

    public void HideShop()
    {
        shopPanel.SetActive(false);
    }

    /// <summary>
    /// Reklamla boost al (alternatif yol)
    /// </summary>
    public void WatchAdForBooster(string boosterType)
    {
        // Rewarded ad göster (Unity Ads, AdMob vb.)
        Debug.Log($"Reklam gösteriliyor: {boosterType}");

        // Reklam başarılı olunca:
        OnAdWatchComplete(boosterType);
    }

    private void OnAdWatchComplete(string boosterType)
    {
        // Günlük limit kontrolü (3 defa)
        int adWatchCount = PlayerPrefs.GetInt("adWatchCount", 0);
        if (adWatchCount >= 3)
        {
            Debug.Log("Günlük reklam limiti doldu.");
            return;
        }

        // Boost ver
        inventory.AddBooster(boosterType, 1);
        PlayerPrefs.SetInt("adWatchCount", adWatchCount + 1);
        PlayerPrefs.Save();

        Debug.Log($"Reklam ödülü verildi: {boosterType}");
    }
}
