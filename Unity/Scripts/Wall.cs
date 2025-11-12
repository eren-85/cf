using UnityEngine;

/// <summary>
/// Duvar objesi - sağdan sola akar, imprint zone'da delik kaydeder
/// </summary>
public class Wall : MonoBehaviour
{
    [Header("Duvar Ayarları")]
    public float wallWidth = 46f;
    public float speed = 160f;

    [Header("Delik Bilgisi")]
    public float? gapY = null;        // Delik Y pozisyonu (null = imprint yapılmamış)
    public float? gapHeight = null;   // Delik yüksekliği
    public bool isImprinted = false;
    public bool hasPassed = false;

    [Header("Görsel")]
    public SpriteRenderer topPart;
    public SpriteRenderer bottomPart;
    public Color unprintedColor = new Color(0.27f, 0.27f, 0.31f);
    public Color printedColor = new Color(0.31f, 0.31f, 0.35f);

    private GameManager gameManager;
    private float playerX;
    private float imprintLeft;
    private float imprintRight;

    private void Start()
    {
        gameManager = GameManager.Instance;
        playerX = gameManager.player.transform.position.x;

        // Imprint zone sınırlarını hesapla
        imprintLeft = gameManager.ScreenToWorldX(gameManager.imprintZoneLeft);
        imprintRight = gameManager.ScreenToWorldX(gameManager.imprintZoneRight);

        // Başlangıçta solid duvar
        SetUnprintedState();
    }

    private void Update()
    {
        // Sola hareket et
        transform.position += Vector3.left * speed * Time.deltaTime;

        // MANUEL PUNCH: Sadece oyuncu mouse basılıyken imprint yap!
        if (!isImprinted && transform.position.x > imprintLeft && transform.position.x < imprintRight)
        {
            if (gameManager.player.isMouseDown)
            {
                TryAutoImprint();
            }
        }

        // Çarpışma kontrolü
        if (!hasPassed && transform.position.x + wallWidth < playerX)
        {
            hasPassed = true;
            CheckCollision();
        }

        // Ekrandan çıkınca yok et
        if (transform.position.x < -wallWidth - 20f)
        {
            Destroy(gameObject);
        }
    }

    private void TryAutoImprint()
    {
        if (isImprinted) return;

        // PlayerController'dan mevcut delik bilgisini al
        PlayerController player = gameManager.player;
        float holeY = player.currentHoleY;
        float holeH = Mathf.Max(gameManager.baseGap, player.currentHoleHeight);

        Imprint(holeY, holeH);
    }

    public void Imprint(float holeY, float holeHeight)
    {
        if (isImprinted) return;

        gapY = holeY;
        gapHeight = holeHeight;
        isImprinted = true;

        // Görsel güncelle
        UpdateVisuals();
    }

    private void SetUnprintedState()
    {
        // Tek solid sprite - tüm ekran yüksekliği
        topPart.color = unprintedColor;
        bottomPart.enabled = false;
    }

    private void UpdateVisuals()
    {
        if (!gapY.HasValue || !gapHeight.HasValue) return;

        float gap = gapY.Value;
        float height = gapHeight.Value;
        float halfHeight = height / 2f;

        // Üst parça
        float topHeight = gap - halfHeight;
        topPart.transform.localScale = new Vector3(1, topHeight, 1);
        topPart.transform.localPosition = new Vector3(0, topHeight / 2f, 0);
        topPart.color = printedColor;

        // Alt parça
        bottomPart.enabled = true;
        float bottomY = gap + halfHeight;
        float bottomHeight = Camera.main.orthographicSize * 2 - bottomY;
        bottomPart.transform.localScale = new Vector3(1, bottomHeight, 1);
        bottomPart.transform.localPosition = new Vector3(0, bottomY + bottomHeight / 2f, 0);
        bottomPart.color = printedColor;
    }

    private void CheckCollision()
    {
        if (!gapY.HasValue || !gapHeight.HasValue)
        {
            // İmprint yapılmamış - ölüm
            gameManager.OnWallPassed(false);
            return;
        }

        // Oyuncunun Y pozisyonu delik içinde mi?
        float playerY = gameManager.player.transform.position.y;
        float gapTop = gapY.Value + gapHeight.Value / 2f;
        float gapBottom = gapY.Value - gapHeight.Value / 2f;

        bool success = playerY >= gapBottom && playerY <= gapTop;
        gameManager.OnWallPassed(success);
    }
}
