using UnityEngine;

/// <summary>
/// Oyuncu boost envanteri
/// </summary>
[System.Serializable]
public class BoosterInventory : MonoBehaviour
{
    [Header("Boost Sayıları")]
    public int holePlusCount = 0;      // Delik Takviye (max delik boyu +%50)
    public int autoTunnelCount = 0;    // Acil Tünel (otomatik delik)
    public int bulletCount = 0;        // Yarı Zaman (bullet-time)

    [Header("Pass & Continue")]
    public int continueCount = 0;      // Devam hakkı
    public bool hasMiniPass = false;
    public bool hasWeeklyPass = false;
    public float passExpiryTime = 0f;

    /// <summary>
    /// Demo için başlangıç boost'ları
    /// </summary>
    public void ResetDemo()
    {
        holePlusCount = 1;
        autoTunnelCount = 1;
        bulletCount = 1;
        continueCount = 0;
    }

    /// <summary>
    /// Envantere boost ekle
    /// </summary>
    public void AddBooster(string boosterType, int amount = 1)
    {
        switch (boosterType.ToLower())
        {
            case "holeplus":
                holePlusCount += amount;
                break;
            case "autotunnel":
                autoTunnelCount += amount;
                break;
            case "bullet":
                bulletCount += amount;
                break;
            case "continue":
                continueCount += amount;
                break;
            default:
                Debug.LogWarning($"Bilinmeyen booster türü: {boosterType}");
                break;
        }

        SaveInventory();
    }

    /// <summary>
    /// Pass aktive et
    /// </summary>
    public void ActivatePass(string passType, int durationDays)
    {
        passExpiryTime = Time.time + (durationDays * 24 * 60 * 60);

        if (passType == "mini")
        {
            hasMiniPass = true;
        }
        else if (passType == "weekly")
        {
            hasWeeklyPass = true;
        }

        SaveInventory();
    }

    /// <summary>
    /// Pass süresi doldu mu?
    /// </summary>
    public bool IsPassActive()
    {
        if (passExpiryTime > 0 && Time.time >= passExpiryTime)
        {
            // Süre dolmuş
            hasMiniPass = false;
            hasWeeklyPass = false;
            passExpiryTime = 0f;
            SaveInventory();
        }

        return hasMiniPass || hasWeeklyPass;
    }

    /// <summary>
    /// Coin çarpanı (pass bonusu)
    /// </summary>
    public float GetCoinMultiplier()
    {
        if (hasWeeklyPass) return 1.3f;
        if (hasMiniPass) return 1.2f;
        return 1.0f;
    }

    /// <summary>
    /// Envanter kaydet (PlayerPrefs)
    /// </summary>
    public void SaveInventory()
    {
        PlayerPrefs.SetInt("holePlus", holePlusCount);
        PlayerPrefs.SetInt("autoTunnel", autoTunnelCount);
        PlayerPrefs.SetInt("bullet", bulletCount);
        PlayerPrefs.SetInt("continue", continueCount);
        PlayerPrefs.SetInt("miniPass", hasMiniPass ? 1 : 0);
        PlayerPrefs.SetInt("weeklyPass", hasWeeklyPass ? 1 : 0);
        PlayerPrefs.SetFloat("passExpiry", passExpiryTime);
        PlayerPrefs.Save();
    }

    /// <summary>
    /// Envanter yükle (PlayerPrefs)
    /// </summary>
    public void LoadInventory()
    {
        holePlusCount = PlayerPrefs.GetInt("holePlus", 0);
        autoTunnelCount = PlayerPrefs.GetInt("autoTunnel", 0);
        bulletCount = PlayerPrefs.GetInt("bullet", 0);
        continueCount = PlayerPrefs.GetInt("continue", 0);
        hasMiniPass = PlayerPrefs.GetInt("miniPass", 0) == 1;
        hasWeeklyPass = PlayerPrefs.GetInt("weeklyPass", 0) == 1;
        passExpiryTime = PlayerPrefs.GetFloat("passExpiry", 0f);

        // Pass kontrolü
        IsPassActive();
    }
}
