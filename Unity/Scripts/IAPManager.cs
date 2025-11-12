using UnityEngine;
using UnityEngine.Purchasing;
using UnityEngine.Purchasing.Extension;

/// <summary>
/// In-App Purchase yöneticisi
/// Unity IAP entegrasyonu için
/// </summary>
public class IAPManager : MonoBehaviour, IDetailedStoreListener
{
    private static IStoreController storeController;
    private static IExtensionProvider storeExtensionProvider;

    // Ürün ID'leri
    public const string CONTINUE_1 = "pp.continue.1";
    public const string CONTINUE_3 = "pp.continue.3";
    public const string BOOST_COIN_MINI = "pp.boost.coinmini";
    public const string BOOST_HOLEPLUS_3 = "pp.boost.holeplus.3";
    public const string PASS_MINI_3 = "pp.pass.mini3";
    public const string PASS_WEEKLY_7 = "pp.pass.weekly7";
    public const string STARTER_PACK = "pp.starter";
    public const string COSMETIC_BUNDLE = "pp.cosmetic.bundle1";

    private GameManager gameManager;
    private BoosterInventory inventory;

    void Start()
    {
        gameManager = GameManager.Instance;
        inventory = gameManager.inventory;

        if (storeController == null)
        {
            InitializePurchasing();
        }
    }

    public void InitializePurchasing()
    {
        if (IsInitialized())
            return;

        var builder = ConfigurationBuilder.Instance(StandardPurchasingModule.Instance());

        // Tüketilebilir ürünler (Consumable)
        builder.AddProduct(CONTINUE_1, ProductType.Consumable);
        builder.AddProduct(CONTINUE_3, ProductType.Consumable);
        builder.AddProduct(BOOST_COIN_MINI, ProductType.Consumable);
        builder.AddProduct(BOOST_HOLEPLUS_3, ProductType.Consumable);
        builder.AddProduct(STARTER_PACK, ProductType.Consumable);
        builder.AddProduct(COSMETIC_BUNDLE, ProductType.Consumable);

        // Abonelik benzeri (Non-Consumable olarak başlayabilir)
        builder.AddProduct(PASS_MINI_3, ProductType.Consumable);
        builder.AddProduct(PASS_WEEKLY_7, ProductType.Consumable);

        UnityPurchasing.Initialize(this, builder);
    }

    private bool IsInitialized()
    {
        return storeController != null && storeExtensionProvider != null;
    }

    public void BuyProduct(string productId)
    {
        if (IsInitialized())
        {
            Product product = storeController.products.WithID(productId);

            if (product != null && product.availableToPurchase)
            {
                Debug.Log($"Satın alınıyor: {product.definition.id}");
                storeController.InitiatePurchase(product);
            }
            else
            {
                Debug.Log("Ürün satın alınamıyor veya bulunamadı.");
            }
        }
        else
        {
            Debug.Log("IAP sistemi henüz hazır değil.");
        }
    }

    // IStoreListener implementasyonu
    public void OnInitialized(IStoreController controller, IExtensionProvider extensions)
    {
        Debug.Log("IAP başarıyla başlatıldı.");
        storeController = controller;
        storeExtensionProvider = extensions;
    }

    public void OnInitializeFailed(InitializationFailureReason error)
    {
        Debug.Log($"IAP başlatılamadı: {error}");
    }

    public void OnInitializeFailed(InitializationFailureReason error, string message)
    {
        Debug.Log($"IAP başlatılamadı: {error} - {message}");
    }

    public PurchaseProcessingResult ProcessPurchase(PurchaseEventArgs args)
    {
        Debug.Log($"Satın alma başarılı: {args.purchasedProduct.definition.id}");

        // Ürün tipine göre envantere ekle
        string productId = args.purchasedProduct.definition.id;

        switch (productId)
        {
            case CONTINUE_1:
                inventory.AddBooster("continue", 1);
                break;

            case CONTINUE_3:
                inventory.AddBooster("continue", 3);
                break;

            case BOOST_COIN_MINI:
                // 5 dakika coin boost (ayrı sistem gerekir)
                Debug.Log("Coin boost aktif (5 dk)");
                break;

            case BOOST_HOLEPLUS_3:
                inventory.AddBooster("holeplus", 3);
                break;

            case PASS_MINI_3:
                inventory.ActivatePass("mini", 3);
                break;

            case PASS_WEEKLY_7:
                inventory.ActivatePass("weekly", 7);
                break;

            case STARTER_PACK:
                inventory.AddBooster("continue", 5);
                // + 1 kozmetik seçtir (UI tarafında)
                Debug.Log("Başlangıç paketi alındı");
                break;

            case COSMETIC_BUNDLE:
                // Kozmetik sistemi ayrı
                Debug.Log("Kozmetik paketi alındı");
                break;

            default:
                Debug.LogWarning($"Bilinmeyen ürün: {productId}");
                break;
        }

        return PurchaseProcessingResult.Complete;
    }

    public void OnPurchaseFailed(Product product, PurchaseFailureReason failureReason)
    {
        Debug.Log($"Satın alma başarısız: {product.definition.storeSpecificId}, sebep: {failureReason}");
    }

    public void OnPurchaseFailed(Product product, PurchaseFailureDescription failureDescription)
    {
        Debug.Log($"Satın alma başarısız: {product.definition.storeSpecificId}, sebep: {failureDescription.reason}");
    }

    // Fiyat gösterimi için
    public string GetLocalizedPrice(string productId)
    {
        if (IsInitialized())
        {
            Product product = storeController.products.WithID(productId);
            if (product != null)
            {
                return product.metadata.localizedPriceString;
            }
        }
        return "N/A";
    }
}
