using UnityEngine;
using System.Collections;

/// <summary>
/// Ana oyun yöneticisi - skor, hız, bullet-time, oyun durumu
/// </summary>
public class GameManager : MonoBehaviour
{
    public static GameManager Instance { get; private set; }

    [Header("Oyun Ayarları")]
    public float baseSpeed = 160f;
    public float acceleration = 2f;
    public float bulletTimeMultiplier = 0.35f;
    public float bulletTimeDuration = 2f;

    [Header("Delik Ayarları")]
    public float baseGap = 84f;
    public float maxHoleSize = 180f;
    public float holeGrowSpeed = 220f;
    public float holeShrinkSpeed = 110f;

    [Header("Duvar Spawn")]
    public float spawnInterval = 0.9f;
    public float imprintZoneLeft = 0.50f;  // Ekranın %50'si
    public float imprintZoneRight = 0.68f; // Ekranın %68'i

    [Header("Oyun Durumu")]
    public int score = 0;
    public int coins = 0;
    public bool isAlive = true;
    public float currentSpeed;

    [Header("Bullet-Time")]
    public float bulletTimeLeft = 0f;
    public bool isBulletTimeActive => bulletTimeLeft > 0f;

    [Header("Referanslar")]
    public PlayerController player;
    public WallSpawner wallSpawner;
    public BoosterInventory inventory;

    private void Awake()
    {
        // Singleton pattern
        if (Instance == null)
        {
            Instance = this;
        }
        else
        {
            Destroy(gameObject);
        }
    }

    private void Start()
    {
        ResetGame();
    }

    public void ResetGame()
    {
        score = 0;
        coins = 0;
        isAlive = true;
        currentSpeed = baseSpeed;
        bulletTimeLeft = 0f;
        Time.timeScale = 1f;

        // Demo için başlangıç boost'ları
        if (inventory != null)
        {
            inventory.ResetDemo();
        }

        if (wallSpawner != null)
        {
            wallSpawner.ClearWalls();
        }
    }

    private void Update()
    {
        if (!isAlive) return;

        // Hız artışı
        float dt = Time.deltaTime;
        currentSpeed += acceleration * dt;

        // Bullet-time güncellemesi
        if (bulletTimeLeft > 0f)
        {
            bulletTimeLeft -= Time.unscaledDeltaTime;
            Time.timeScale = bulletTimeMultiplier;

            if (bulletTimeLeft <= 0f)
            {
                bulletTimeLeft = 0f;
                Time.timeScale = 1f;
            }
        }
    }

    public void ActivateBulletTime()
    {
        if (inventory.bulletCount > 0)
        {
            bulletTimeLeft = bulletTimeDuration;
            inventory.bulletCount--;
        }
    }

    public void ActivateAutoTunnel(Wall targetWall)
    {
        if (inventory.autoTunnelCount > 0 && targetWall != null)
        {
            float playerY = player.transform.position.y;
            targetWall.Imprint(playerY, baseGap);
            inventory.autoTunnelCount--;
        }
    }

    public void ActivateHolePlus()
    {
        if (inventory.holePlusCount > 0)
        {
            maxHoleSize = 270f;
            inventory.holePlusCount--;
            StartCoroutine(HolePlusTimer(60f));
        }
    }

    private IEnumerator HolePlusTimer(float duration)
    {
        yield return new WaitForSeconds(duration);
        maxHoleSize = 180f; // Reset
    }

    public void OnWallPassed(bool success)
    {
        if (success)
        {
            score++;
            coins++;
        }
        else
        {
            Die();
        }
    }

    public void Die()
    {
        isAlive = false;
        Time.timeScale = 0f;
        Debug.Log($"Oyun Bitti! Skor: {score}, Coin: {coins}");
    }

    // Ekran koordinatlarını dünya koordinatlarına çevir
    public float ScreenToWorldX(float screenPercent)
    {
        Camera cam = Camera.main;
        float screenWidth = Screen.width;
        Vector3 worldPos = cam.ScreenToWorldPoint(new Vector3(screenWidth * screenPercent, 0, cam.nearClipPlane));
        return worldPos.x;
    }
}
